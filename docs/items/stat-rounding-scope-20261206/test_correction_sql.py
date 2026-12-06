"""Offline validation; actual MariaDB execution is a separate required gate."""
import copy
import hashlib
import unittest

import correction_sql as sql


def example():
    before={field:10 for field in sql.FIELDS}
    after=dict(before,ac=7,hp=15,heroic_str=3)
    return {'columns':sorted(['id','Name','focus','damage','delay',*sql.FIELDS]),
            'items':[{'id':101,'before_hash':'a'*64,'before':before,'after':after},
                     {'id':102,'before_hash':'b'*64,'before':before.copy(),'after':after.copy()}]}


def projected(plan):
    metadata='schema\t'+sql.names_hash(plan['columns'])+'\t'+'f'*64
    return '\n'.join([metadata,*[str(row['id'])+'\t'+row['before_hash']+'\t'+str(index+1)*64
                                  for index,row in enumerate(plan['items'])],metadata])+'\n'


def bind(plan,output=None):
    return sql.bind_projection(plan,projected(plan) if output is None else output,
        projection_sha256=hashlib.sha256(sql.projection_sql(plan).encode()).hexdigest())


class CorrectionSql(unittest.TestCase):
    def test_projection_is_read_only_and_preserves_other_columns(self):
        plan=example();query=sql.projection_sql(plan,batch_size=1)
        self.assertIn('START TRANSACTION WITH CONSISTENT SNAPSHOT, READ ONLY;',query)
        self.assertTrue(query.endswith('ROLLBACK;\n'))
        self.assertNotRegex(query,r'\b(UPDATE|INSERT|DELETE|CREATE|DROP)\b')
        self.assertEqual(query.count('FROM items i JOIN ('),2)
        self.assertIn('unsafe-storage',query)
        for field in ('Name','focus','damage','delay','id'):
            self.assertIn('`i`.`'+field+'`',query)
            self.assertNotIn('`desired`.`'+field+'`',query)
        for field in sql.FIELDS:self.assertIn('`desired`.`'+field+'`',query)

    def test_full_vector_and_identity_validation(self):
        mutations=[lambda p:p['items'].append(copy.deepcopy(p['items'][0])),
                   lambda p:p['items'][0]['before'].pop('hp'),
                   lambda p:p['items'][0]['after'].update(hp=True),
                   lambda p:p['items'][0]['after'].update(hp=2147483648),
                   lambda p:p['items'][0].update(id=0),
                   lambda p:p['items'][0].update(before_hash='x'*64),
                   lambda p:p['items'][0].update(after=p['items'][0]['before'].copy()),
                   lambda p:p['columns'].append('unsafe`column')]
        for mutate in mutations:
            with self.subTest(mutation=mutations.index(mutate)):
                plan=example();mutate(plan)
                with self.assertRaises(ValueError):sql.projection_sql(plan)

    def test_projection_rejects_drift_missing_duplicate_and_schema(self):
        plan=example();text=projected(plan)
        variants=[text.replace('a'*64,'c'*64),
                  '\n'.join(text.splitlines()[:-1]),
                  text.replace('102\t','101\t'),
                  text.replace('102\t','103\t'),
                  text.replace('schema','unsafe-storage'),
                  text.replace('f'*64,'e'*64,1),
                  text.replace(sql.names_hash(plan['columns']),'d'*64),
                  text.replace('1'*64,'a'*64)]
        for output in variants:
            with self.subTest(output_sha=hashlib.sha256(output.encode()).hexdigest()):
                with self.assertRaises(ValueError):bind(plan,output)
        with self.assertRaises(ValueError):sql.bind_projection(plan,text,projection_sha256='0'*64)

    def test_plan_and_proof_are_bound(self):
        plan=example();proof=bind(plan)
        mutations=[lambda p:p.update(plan_sha256='0'*64),
                   lambda p:p.update(projection_sql_sha256='0'*64),
                   lambda p:p.update(projection_output_sha256='bad'),
                   lambda p:p.update(schema_sha256='bad'),
                   lambda p:p['items'].append(copy.deepcopy(p['items'][0])),
                   lambda p:p['items'][0].update(before_hash='c'*64),
                   lambda p:p['items'][0].update(after_hash='a'*64)]
        for mutate in mutations:
            changed=copy.deepcopy(proof);mutate(changed)
            with self.assertRaises(ValueError):sql.generate(plan,changed)
        plan['items'][0]['after']['hp']=20
        with self.assertRaises(ValueError):sql.generate(plan,proof)

    def test_atomic_fullrow_guards_precede_writes_and_commit(self):
        plan=example();query=sql.generate(plan,bind(plan))
        self.assertIn('EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;',query)
        self.assertIn('ISOLATION LEVEL SERIALIZABLE; START TRANSACTION;',query)
        self.assertLess(query.index('FOR UPDATE'),query.index(' UPDATE items'))
        self.assertLess(query.index('Correction afterimage mismatch'),query.index('COMMIT;'))
        self.assertIn('actual<>old_hash AND actual<>new_hash',query)
        self.assertIn('Missing correction item',query)
        self.assertIn('information_schema.TRIGGERS',query)
        update=query.split(' UPDATE items',1)[1].split(';',1)[0].split(' SET ',1)[1]
        self.assertEqual(update.count('=v.'),24)
        for field in sql.FIELDS:self.assertIn('i.`'+field+'`=v.`'+field+'`',update)
        for field in ('Name','focus','damage','delay','id'):
            self.assertNotIn('i.`'+field+'`=',update)
        self.assertNotIn('nightcap_rounding',query)

    def test_inverse_swaps_hashes_and_restores_explicit_before(self):
        plan=example();proof=bind(plan)
        forward=sql.generate(plan,proof);inverse=sql.generate(plan,proof,reverse=True)
        self.assertIn("(101,'"+'a'*64+"','"+'1'*64+"',",forward)
        self.assertIn("(101,'"+'1'*64+"','"+'a'*64+"',"+','.join('10' for _ in sql.FIELDS)+')',inverse)
        self.assertIn(sql.PROC+'_inverse',inverse)
        self.assertNotEqual(forward,inverse)


if __name__=='__main__':unittest.main()

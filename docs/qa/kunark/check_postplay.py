"""Recovery proof must reject missing evidence, missing play and silent drift."""
import unittest

import postplay


class Recovery(unittest.TestCase):
    def test_removal_interlocks(self):
        import sqlite3
        with sqlite3.connect(":memory:") as db:
            db.execute("attach database ':memory:' as rc25returned")
            for name in ("items", "rc25returned.items"):
                db.execute(f"create table {name}(id integer primary key, augslot3type integer)")
            db.executemany("insert into items values (?,22)", [(i,) for i in range(376)])
            db.executemany("insert into rc25returned.items values (?,0)", [(i,) for i in range(376)])
            db.executemany("insert into items values (?,0)", [(i,) for i in postplay.REWARDS])
            for table, columns in postplay.STORES.items():
                db.execute(f"create table {table}(" + ",".join(("item_id", *columns)) + ")")
            for table in ("character_tasks", "completed_tasks", "character_activities"):
                db.execute(f"create table {table}(taskid)")

            def read(query):
                return "\n".join(str(row[0]) for row in db.execute(query))

            self.assertEqual(postplay.removal_risks(read), {})
            for table, columns in postplay.STORES.items():
                db.execute(f"insert into {table}(item_id) values (828034)")
                if columns:
                    db.execute(f"insert into {table}(item_id,{columns[2]}) values(1,99)")
                    db.execute(f"insert into {table}(item_id,{columns[0]}) values(456,963221)")
                self.assertEqual(postplay.removal_risks(read), {table: 3 if columns else 1})
                db.execute(f"delete from {table}")
            db.execute("insert into completed_tasks values (9863)")
            self.assertEqual(postplay.removal_risks(read), {"completed_tasks": 1})
            db.execute("delete from items where id=828034")
            with self.assertRaises(ValueError):
                postplay.removal_risks(read)

    def test_sample(self):
        def read(query):
            self.assertTrue(query.startswith("select ") and "order by" in query)
            return "1\t2"

        proof = postplay.capture(read)
        postplay.verify(proof, proof.copy())
        with self.assertRaises(ValueError):
            postplay.verify(proof, {})
        with self.assertRaisesRegex(ValueError, "Missing post-play"):
            blank = postplay.capture(lambda _: "")
            postplay.verify(blank, blank)
        for key in proof:
            with self.assertRaisesRegex(ValueError, key):
                postplay.verify(proof, {**proof, key: [1, "changed"]})


if __name__ == "__main__":
    unittest.main()

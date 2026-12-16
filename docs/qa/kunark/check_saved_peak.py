"""Opt-in MariaDB integration test. No mounted data, no external network."""
import subprocess
import time
import unittest
import saved_peak


class Peak(unittest.TestCase):
    def test_private_pair(self):
        cid = subprocess.check_output([
            "docker", "run", "--rm", "-d", "--network=none", "--tmpfs", "/var/lib/mysql",
            "-e", "MARIADB_ALLOW_EMPTY_ROOT_PASSWORD=1", "mariadb:10.11"
        ], text=True).strip()
        self.addCleanup(subprocess.check_call, ["docker", "stop", "-t", "3", cid])
        host = cid[:12]

        def sql(query, refused=None):
            result = subprocess.run(["docker", "exec", "-i", cid, "mariadb", "-BN"],
                                    input="USE peq;\n" + query, text=True, capture_output=True)
            if refused:
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(refused, result.stderr)
                print(result.stderr.strip().splitlines()[-1])
            else:
                self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout.strip()

        for _ in range(90):
            if subprocess.call(["docker", "exec", cid, "mariadb", "-h127.0.0.1", "-e",
                                "CREATE DATABASE IF NOT EXISTS peq"], stderr=subprocess.DEVNULL) == 0:
                break
            time.sleep(1)
        sql("""CREATE TABLE login_world_servers AS SELECT 'Nightcap Kunark QA' long_name;
        CREATE TABLE character_data(id INT);
        CREATE TABLE zone_state_spawns(zone_id INT);
        CREATE TABLE spawn_events(zone TEXT);
        CREATE TABLE respawn_times(id INT);
        CREATE TABLE spawn2(id INT,zone TEXT);
        CREATE TABLE spawn_condition_values(zone VARCHAR(32), id INT, value INT, instance_id INT,
            PRIMARY KEY(zone,id,instance_id)) ENGINE=InnoDB;
        CREATE TABLE rc24_saved LIKE spawn_condition_values;
        CREATE TABLE spawn_conditions(zone TEXT,id INT,name TEXT,value INT);
        INSERT INTO spawn_conditions VALUES ('veeshan',1,'VeeshanOld',0),('veeshan',2,'VeeshanNew',1);
        INSERT INTO spawn_condition_values VALUES ('veeshan',1,0,0),('veeshan',2,1,0);""")
        hold = saved_peak.stage(host)
        restore = saved_peak.stage(host, True)
        for table in ["rc24_saved", "spawn_condition_values"]:
            sql(f"INSERT INTO {table} VALUES ('veeshan',1,0,2);")
            sql(hold, "Unexpected saved VP state")
            sql(f"DELETE FROM {table} WHERE instance_id=2;")
        sql("UPDATE spawn_condition_values SET value=1 WHERE id=1;")
        sql(hold, "Unexpected saved VP state")
        sql("UPDATE spawn_condition_values SET value=0 WHERE id=1;")
        before = sql("CHECKSUM TABLE spawn_condition_values,rc24_saved;")
        sql(hold)
        sql("UPDATE spawn_conditions SET value=1-value; INSERT INTO rc24_saved VALUES ('other',1,0,0);")
        sql(restore, "Peak migration incomplete")
        self.assertEqual(sql("SELECT COUNT(*) FROM spawn_condition_values;"), "0")
        sql("DELETE FROM rc24_saved WHERE zone='other';")
        sql(restore)
        self.assertEqual(sql("SELECT value FROM spawn_condition_values ORDER BY id;"), "1\n0")
        sql("DELETE FROM spawn_condition_values; INSERT INTO spawn_condition_values SELECT * FROM rc24_saved; DELETE FROM rc24_saved;")
        after = sql("CHECKSUM TABLE spawn_condition_values,rc24_saved;")
        print(before, after, sep="\n")
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()

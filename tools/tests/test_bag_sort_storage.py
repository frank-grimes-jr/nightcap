"""Exercise the C++ sorter's real SQL in a disposable, network-disabled MariaDB.

Usage: python test_bag_sort_storage.py /path/to/mariadbd /path/to/fixture
For a WebAssembly fixture pass node and the generated JavaScript as two arguments.
"""
import subprocess
import sys
import tempfile


def check_storage(server, fixture):
    stage, _, transaction = subprocess.check_output([*fixture, "--sql"], text=True).splitlines()
    with tempfile.TemporaryDirectory(prefix="nightcap-bags-") as directory:
        def bootstrap(sql, expected_error=None):
            result = subprocess.run(
                [server, "--no-defaults", "--bootstrap", "--console", "--skip-networking",
                 "--innodb-buffer-pool-size=16M", f"--datadir={directory}"],
                input=sql + "\n", text=True, errors="replace", capture_output=True, timeout=40,
            )
            if expected_error:
                assert result.returncode and expected_error.lower() in (result.stderr + result.stdout).lower(), (result.returncode, result.stderr[-1600:], result.stdout[-400:])
            elif result.returncode:
                raise RuntimeError(result.stderr + result.stdout)

        def check(condition):
            # The check constraint raises an error even without strict SQL mode.
            return f"INSERT INTO assertions VALUES (({condition}));"

        setup = """CREATE DATABASE bagtest;
USE bagtest;
CREATE TABLE inventory(character_id INT, slot_id INT, item_id INT, guid INT, charges INT, metadata VARBINARY(64), PRIMARY KEY(character_id,slot_id)) ENGINE=InnoDB;
CREATE TABLE assertions(ok INT NOT NULL CHECK(ok=1)) ENGINE=InnoDB;
INSERT INTO inventory VALUES (7,251,8,111,12,'augments'),(7,252,8,222,1,'bound'),(7,253,9,333,32767,'ornament'),(8,251,8,111,12,'other character');
"""
        original = "SELECT COUNT(*)=3 FROM inventory WHERE character_id=7 AND (slot_id,guid) IN ((251,111),(252,222),(253,333))"
        bootstrap(setup + "START TRANSACTION;\n" + stage + ";\n" + check("ROW_COUNT()=3"))
        # The open transaction above ended with a disconnect.
        bootstrap("USE bagtest;\n" + check(original))
        bootstrap("USE bagtest;\nSTART TRANSACTION;\n" + transaction + ";", "Bag storage unavailable")
        bootstrap("USE bagtest;\nUPDATE inventory SET charges=11 WHERE character_id=7 AND slot_id=251;\n"
                  "START TRANSACTION;\n" + stage + ";\n" + check("ROW_COUNT()=2") + "\nROLLBACK;\n" + check(original))
        bootstrap("USE bagtest;\n" + transaction + ";", "Bag inventory changed")
        bootstrap("USE bagtest;\n" + check(original) + "\nUPDATE inventory SET charges=12 WHERE character_id=7 AND slot_id=251;\n"
                  "INSERT INTO inventory VALUES(7,10251,90,123,1,'reserved');\n" +
                  transaction + ";", "duplicate")
        bootstrap("USE bagtest;\n" + check(original) + "\nDELETE FROM inventory WHERE character_id=7 AND slot_id=10251;\n" +
                  transaction + ";")
        bootstrap("USE bagtest;\n" + check(
            "SELECT COUNT(*)=4 FROM inventory WHERE (character_id,slot_id,guid,charges,metadata) IN "
            "((7,252,111,12,'augments'),(7,253,222,1,'bound'),(7,251,333,32767,'ornament'),(8,251,111,12,'other character'))"
        ) + "\n" + check("SELECT COUNT(*)=4 FROM inventory"))
    print("MariaDB passed full-bag rotation, metadata, owner isolation, stale quantities, collision and disconnect rollback.")


if __name__ == "__main__":
    check_storage(sys.argv[1], sys.argv[2:])

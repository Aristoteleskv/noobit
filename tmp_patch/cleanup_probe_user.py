import subprocess

MYSQL = r"C:\xampp\mysql\bin\mysql.exe"
UID = "4500027"


def q(sql):
    return subprocess.run([MYSQL, "-u", "root", "-P", "3504", "-N", "-e", sql],
                          capture_output=True, text=True)


r = q("SELECT TABLE_NAME FROM information_schema.COLUMNS WHERE TABLE_SCHEMA='e2' AND COLUMN_NAME='usuario_id'")
tables = [x.strip() for x in r.stdout.splitlines() if x.strip()]
stmts = [f"DELETE FROM e2.{t} WHERE usuario_id={UID};" for t in tables]
stmts.append(f"DELETE FROM e2.usuarios WHERE id={UID};")
cleanup = q(" ".join(stmts))
print("tables cleaned:", len(tables), "stderr:", cleanup.stderr[:300])
check = q(f"SELECT COUNT(1) FROM e2.usuarios WHERE id={UID}")
print("remaining:", check.stdout.strip())

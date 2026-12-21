def validate_pid(pid,confirmation):
    pid=int(pid)
    if pid<2 or str(pid)!=str(confirmation):raise ValueError("Type the exact PID to confirm")
    return pid

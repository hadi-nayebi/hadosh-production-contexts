"""Every movie frame has its own native Cycles render, including question and ending."""
def frames():
    return list(range(1,2561))
if __name__=="__main__":
    import sys
    a,b=map(int,sys.argv[1:])
    print(*[f for f in frames() if a<=f<=b])

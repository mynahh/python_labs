def bubble_sort(nums):
    out=nums.copy()
    ln=len(out)
    for i in range(ln):
        for j in range(0,ln-i-1):
            if out[j]>out[j+1]:
                out[j],out[j+1]=out[j+1],out[j]
    return out

def insertion_sort(nums):
    out=nums.copy()
    for i in range(1,len(out)):
        key=out[i]
        j=i-1
        while j>= 0 and out[j] >key:
            out[j+1]=out[j]
            j-=1
        out[j+1]=key
    return out

def selection_sort(nums):
    out=nums.copy()
    n=len(out)
    for i in range(n):
        mn=i
        for j in range(i+1,n):
            if out[j]<out[mn]:
                mn=j
        out[i],out[mn] = out[mn],out[i]
    return out

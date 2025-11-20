def f(x):
    y = []
    for i in x:
        if i % 2 == 0:
            y.append(i)
    return y

x = [1, 2, 3, 4, 5]
y = f(x)
print(y)
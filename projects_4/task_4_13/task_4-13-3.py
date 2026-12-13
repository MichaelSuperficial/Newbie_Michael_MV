# -*- coding: utf-8 -*-
"""Задание 4-13-3. Факториал N!."""

n = int(input("Введите N: "))

if n < 0:
    print("Факториал определён только для неотрицательных чисел.")
else:
    fact = 1
    i = 1
    while i <= n:
        fact = fact * i
        i = i + 1
    print(f"{n}! = {fact}")

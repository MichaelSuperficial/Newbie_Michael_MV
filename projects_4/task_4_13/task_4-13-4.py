# -*- coding: utf-8 -*-
"""Задание 4-13-4. Сумма первых N натуральных чисел."""

n = int(input("Введите N: "))
total = 0
i = 1

while i <= n:
    total = total + i
    i = i + 1

print("Сумма чисел от 1 до", n, ":", total)

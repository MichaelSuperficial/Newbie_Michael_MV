# -*- coding: utf-8 -*-
"""Задание 4-9-1. Максимум из двух чисел."""

x = float(input("Введите число X: "))
y = float(input("Введите число Y: "))

if x > y:
    max_value = x
else:
    max_value = y

print("Максимальное число:", max_value)

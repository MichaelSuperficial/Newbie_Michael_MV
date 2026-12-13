# -*- coding: utf-8 -*-
"""Задание 4-13-1. Минимум из четырёх чисел."""

a = float(input("Введите a: "))
b = float(input("Введите b: "))
c = float(input("Введите c: "))
d = float(input("Введите d: "))

minimum = a
if b < minimum:
    minimum = b
if c < minimum:
    minimum = c
if d < minimum:
    minimum = d

print("Минимальное число:", minimum)

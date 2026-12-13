# -*- coding: utf-8 -*-
"""Задание 4-11-2. Скалярное произведение двух векторов (цикл while)."""

a = [1, 2, 3]
b = [4, 5, 6]
n = len(a)
i = 0
scalar = 0

while i < n:
    scalar = scalar + a[i] * b[i]
    i = i + 1

print("Скалярное произведение двух векторов:", scalar)

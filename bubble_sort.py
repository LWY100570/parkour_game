#!/usr/bin/env python3
"""
Bubble Sort Algorithm Implementation

Bubble sort is a simple sorting algorithm that repeatedly traverses the list to be sorted,
compares adjacent elements and swaps their positions, causing larger elements to "bubble" to the end of the list.
"""

def bubble_sort(arr):
    """
    对列表进行冒泡排序

    参数:
        arr: 要排序的列表（原地排序）

    返回:
        排序后的列表（与输入是同一个列表）
    """
    n = len(arr)

    # 外层循环控制遍历的轮数
    for i in range(n):
        # 优化：设置一个标志，如果某一轮没有发生交换，说明已经有序
        swapped = False

        # 内层循环进行相邻元素的比较和交换
        # 注意：每完成一轮，最大的元素会到末尾，所以每轮比较的次数可以减少i次
        for j in range(0, n - i - 1):
            # 如果当前元素大于下一个元素，则交换它们
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True

        # 如果没有发生交换，说明列表已经有序，可以提前退出
        if not swapped:
            break

    return arr


def bubble_sort_optimized(arr):
    """
    优化的冒泡排序（记录最后交换的位置）

    参数:
        arr: 要排序的列表（原地排序）

    返回:
        排序后的列表（与输入是同一个列表）
    """
    n = len(arr)

    # 记录最后一次交换的位置
    last_swap_pos = n - 1

    while last_swap_pos > 0:
        new_last_swap_pos = 0

        for i in range(last_swap_pos):
            if arr[i] > arr[i + 1]:
                arr[i], arr[i + 1] = arr[i + 1], arr[i]
                new_last_swap_pos = i

        # 如果没有发生交换，说明已经有序
        if new_last_swap_pos == 0:
            break

        last_swap_pos = new_last_swap_pos

    return arr


def main():
    """测试冒泡排序算法"""
    # 测试用例
    test_cases = [
        [64, 34, 25, 12, 22, 11, 90],
        [5, 2, 8, 1, 9],
        [1, 2, 3, 4, 5],  # 已排序
        [5, 4, 3, 2, 1],  # 逆序
        [3, 3, 3, 3],     # 相同元素
        [],               # 空列表
        [42]              # 单个元素
    ]

    print("测试普通冒泡排序:")
    for i, test_arr in enumerate(test_cases, 1):
        # 复制列表，避免修改原始测试数据
        arr_copy = test_arr.copy()
        sorted_arr = bubble_sort(arr_copy)
        print(f"测试 {i}: {test_arr} -> {sorted_arr}")

    print("\n测试优化版冒泡排序:")
    for i, test_arr in enumerate(test_cases, 1):
        arr_copy = test_arr.copy()
        sorted_arr = bubble_sort_optimized(arr_copy)
        print(f"测试 {i}: {test_arr} -> {sorted_arr}")


if __name__ == "__main__":
    main()
def fibonacci(n: int) -> list[int]:
    """フィボナッチ数列の最初の n 項を返す"""
    if n <= 0:
        return []

    sequence = [0]
    if n == 1:
        return sequence

    sequence.append(1)
    while len(sequence) < n:
        sequence.append(sequence[-1] + sequence[-2])

    return sequence

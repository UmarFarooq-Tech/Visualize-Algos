"""Watch and hear sorting algorithms.

Keys: 1 bubble, 2 insertion, 3 quick, 4 merge, R reshuffle, ESC quit.
"""
import random

import numpy as np
import pygame

WIDTH, HEIGHT = 900, 500
N = 90
FPS = 60


def bubble_sort(a):
    for end in range(len(a) - 1, 0, -1):
        swapped = False
        for i in range(end):
            if a[i] > a[i + 1]:
                a[i], a[i + 1] = a[i + 1], a[i]
                swapped = True
            yield i + 1
        if not swapped:
            return


def insertion_sort(a):
    for i in range(1, len(a)):
        j = i
        while j > 0 and a[j - 1] > a[j]:
            a[j - 1], a[j] = a[j], a[j - 1]
            j -= 1
            yield j


def quick_sort(a, low=0, high=None):
    if high is None:
        high = len(a) - 1
    if low >= high:
        return

    # A random pivot avoids the worst case on sorted input
    p = random.randint(low, high)
    a[p], a[high] = a[high], a[p]
    pivot, store = a[high], low
    for i in range(low, high):
        if a[i] < pivot:
            a[i], a[store] = a[store], a[i]
            store += 1
        yield i
    a[store], a[high] = a[high], a[store]
    yield store

    yield from quick_sort(a, low, store - 1)
    yield from quick_sort(a, store + 1, high)


def merge_sort(a, low=0, high=None):
    if high is None:
        high = len(a)
    if high - low < 2:
        return

    mid = (low + high) // 2
    yield from merge_sort(a, low, mid)
    yield from merge_sort(a, mid, high)

    left, right = a[low:mid], a[mid:high]
    i = j = 0
    for k in range(low, high):
        if j >= len(right) or (i < len(left) and left[i] <= right[j]):
            a[k] = left[i]
            i += 1
        else:
            a[k] = right[j]
            j += 1
        yield k


ALGORITHMS = {
    pygame.K_1: ("Bubble Sort", bubble_sort),
    pygame.K_2: ("Insertion Sort", insertion_sort),
    pygame.K_3: ("Quick Sort", quick_sort),
    pygame.K_4: ("Merge Sort", merge_sort),
}


def make_tones():
    """One short beep per bar height. Returns None if there is no audio."""
    if not pygame.mixer.get_init():
        return None
    rate, _, channels = pygame.mixer.get_init()
    t = np.linspace(0, 0.03, int(rate * 0.03), endpoint=False)
    envelope = np.sin(np.pi * t / 0.03)
    tones = []
    for value in range(N):
        wave = np.sin(2 * np.pi * (200 + value * 10) * t) * envelope
        samples = (wave * 3000).astype(np.int16)
        if channels > 1:
            samples = np.repeat(samples[:, None], channels, axis=1)
        tones.append(pygame.sndarray.make_sound(samples.copy()))
    return tones


def main():
    pygame.mixer.pre_init(44100, -16, 1)
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Sorting Visualizer")
    font = pygame.font.SysFont("consolas,menlo,dejavusansmono", 20)
    clock = pygame.time.Clock()
    tones = make_tones()

    values = random.sample(range(1, N + 1), N)
    name, sorter = ALGORITHMS[pygame.K_3]
    steps = sorter(values)
    active = None
    bar_w = WIDTH / N
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in ALGORITHMS or event.key == pygame.K_r:
                    if event.key in ALGORITHMS:
                        name, sorter = ALGORITHMS[event.key]
                    random.shuffle(values)
                    steps = sorter(values)

        active = next(steps, None)
        if active is not None and tones:
            tones[values[active] - 1].play()

        screen.fill((15, 15, 25))
        for i, v in enumerate(values):
            h = v / N * (HEIGHT - 50)
            color = (255, 90, 90) if i == active else (90, 170, 255)
            pygame.draw.rect(screen, color, (i * bar_w, HEIGHT - h, bar_w - 1, h))
        label = f"{name}   [1-4] algorithm  [R] shuffle"
        screen.blit(font.render(label, True, (230, 230, 230)), (10, 10))
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()

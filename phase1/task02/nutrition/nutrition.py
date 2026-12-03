"""P08 | 水果热量 (Nutrition Facts)

按照 FDA 水果热量表查询每份水果的热量；表外名称不输出任何内容。
"""

CALORIES = {
    "apple": 130,
    "avocado": 50,
    "banana": 110,
    "cantaloupe": 50,
    "grapefruit": 60,
    "grapes": 90,
    "honeydew melon": 50,
    "kiwifruit": 90,
    "lemon": 15,
    "lime": 20,
    "nectarine": 60,
    "orange": 80,
    "peach": 60,
    "pear": 100,
    "pineapple": 50,
    "plums": 70,
    "strawberries": 50,
    "sweet cherries": 100,
    "tangerine": 50,
    "watermelon": 80,
}


def main() -> None:
    item = input("Item: ").strip().lower()
    if item in CALORIES:
        print(f"Calories: {CALORIES[item]}")


if __name__ == "__main__":
    main()

from game import Game

if __name__ == "__main__":
    print("=" * 60)
    print("ELEMENTAL WARS - БИТВА С ЗОМБИ-ТИТАНОМ")
    print("=" * 60)
    print("УПРАВЛЕНИЕ:")
    print("WASD/Стрелки - движение")
    print("ЛКМ - обычная атака")
    print("1 - Огненная стрела")
    print("2 - Водяная стрела")
    print("3 - Разряд молнии")
    print("T - открыть дерево талантов")
    print("ESC - выход/закрыть")
    print("=" * 60)
    print("БОСС НА 10 УРОВНЕ:")
    print("• 4 фазы с разными атаками")
    print("• Призывает скелетов-лучников")
    print("• Ядовитые облака")
    print("• Ударные волны")
    print("=" * 60)
    
    game = Game()
    game.run()
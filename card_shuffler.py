import random

class CardShuffler:
    SUITS = ["Hearts", "Diamonds", "Clubs", "Spades"]
    RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]

    def __init__(self, num_decks=1, include_jokers=False, draw_count=0, num_shuffles=1, seed=None):
        self.num_decks = num_decks
        self.include_jokers = include_jokers
        self.draw_count = draw_count
        self.num_shuffles = num_shuffles
        self.seed = seed
        self.deck = self._create_deck()

    def _create_deck(self):
        """Generate one or more standard decks"""
        deck = [f"{rank} of {suit}" for suit in self.SUITS for rank in self.RANKS] * self.num_decks
        if self.include_jokers:
            deck += ["Joker"] * 2 * self.num_decks
        return deck

    def shuffle_and_draw(self):
        """Shuffle the deck and optionally draw cards"""
        if self.seed is not None:
            random.seed(self.seed)
        deck_copy = self.deck.copy()
        random.shuffle(deck_copy)
        drawn = deck_copy[:self.draw_count] if self.draw_count > 0 else []
        return deck_copy, drawn

    def shuffle_multiple(self):
        """Repeat shuffle/draw multiple times"""
        results = []
        for i in range(self.num_shuffles):
            if self.seed is not None:
                random.seed(self.seed + i)
            deck_copy, drawn = self.shuffle_and_draw()
            results.append({
                "deck": deck_copy,
                "drawn": drawn
            })
        return results

    def __str__(self):
        if self.num_shuffles == 1:
            deck_copy, drawn = self.shuffle_and_draw()
            drawn_str = ", ".join(drawn) if drawn else "None drawn"
            return f"Deck shuffled ({len(deck_copy)} cards). Drawn: {drawn_str}"
        else:
            results = self.shuffle_multiple()
            lines = []
            for i, result in enumerate(results, 1):
                drawn_str = ", ".join(result["drawn"]) if result["drawn"] else "None drawn"
                lines.append(f"Shuffle {i}: Drawn -> {drawn_str}")
            return "\n".join(lines)


if __name__ == "__main__":
    num_decks = int(input("Number of decks (default 1): ") or "1")
    include_jokers = input("Include jokers? (y/n): ").lower() == "y"
    draw_count = int(input("Draw how many cards (0 for none): ") or "0")
    num_shuffles = int(input("Number of shuffles: ") or "1")
    seed_input = input("Random seed (optional): ")
    seed = int(seed_input) if seed_input else None

    shuffler = CardShuffler(num_decks, include_jokers, draw_count, num_shuffles, seed)
    print(shuffler)

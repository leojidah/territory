from territory_game import *
from ai_player import AIPlayer
import unittest

class TestTerritoryGame(unittest.TestCase):
    
    def setUp(self):
        self.game = TerritoryGame()
    
    def test_initial_setup(self):
        self.assertEqual(self.game.current_player, Player.PLAYER1)
        self.assertFalse(self.game.game_over)
        self.assertIsNone(self.game.winner)
        
        for player, state in self.game.player_states.items():
            self.assertEqual(len(state.hand), 3)
            self.assertEqual(len(state.starting_positions), 2)
            self.assertEqual(len(state.controlled_territories), 2)
    
    def test_board_initialization(self):
        self.assertEqual(self.game.board.size, 7)
        
        p1_start_positions = [Position(0, 3), Position(3, 0)]
        p2_start_positions = [Position(6, 3), Position(3, 6)]
        
        for pos in p1_start_positions:
            tile = self.game.board.get_tile(pos)
            self.assertIsNotNone(tile)
            self.assertEqual(tile.controlled_by, Player.PLAYER1)
        
        for pos in p2_start_positions:
            tile = self.game.board.get_tile(pos)
            self.assertIsNotNone(tile)
            self.assertEqual(tile.controlled_by, Player.PLAYER2)
    
    def test_valid_placement_rules(self):
        p1_state = self.game.player_states[Player.PLAYER1]
        territory_card = Card(CardType.TERRITORY, Player.PLAYER1)
        
        valid_pos = Position(0, 2)
        self.assertTrue(self.game.is_valid_placement(valid_pos, territory_card))
        
        invalid_pos = Position(6, 6)
        self.assertFalse(self.game.is_valid_placement(invalid_pos, territory_card))
    
    def test_card_placement(self):
        p1_state = self.game.player_states[Player.PLAYER1]
        territory_card = Card(CardType.TERRITORY, Player.PLAYER1)
        p1_state.hand = [territory_card]
        
        position = Position(0, 2)
        success = self.game.place_card(position, territory_card)
        
        self.assertTrue(success)
        self.assertIn(position, p1_state.controlled_territories)
        
        tile = self.game.board.get_tile(position)
        self.assertIsNotNone(tile.card)
        self.assertEqual(tile.card.card_type, CardType.TERRITORY)
        self.assertEqual(tile.controlled_by, Player.PLAYER1)
    
    def test_crown_placement_rules(self):
        p1_state = self.game.player_states[Player.PLAYER1]
        crown_card = Card(CardType.CROWN, Player.PLAYER1)
        
        controlled_pos = Position(0, 3)
        self.assertTrue(self.game.is_valid_placement(controlled_pos, crown_card))
        
        uncontrolled_pos = Position(6, 6)
        self.assertFalse(self.game.is_valid_placement(uncontrolled_pos, crown_card))
    
    def test_scoring_calculation(self):
        p1_state = self.game.player_states[Player.PLAYER1]
        initial_score = p1_state.score
        
        territory_card = Card(CardType.TERRITORY, Player.PLAYER1)
        p1_state.hand = [territory_card]
        
        position = Position(0, 2)
        self.game.place_card(position, territory_card)
        
        self.assertGreater(p1_state.score, initial_score)
    
    def test_turn_switching(self):
        initial_player = self.game.current_player
        self.game.switch_turn()
        self.assertNotEqual(self.game.current_player, initial_player)
    
    def test_win_condition_territory_control(self):
        p1_state = self.game.player_states[Player.PLAYER1]
        
        for i in range(25):
            p1_state.controlled_territories.add(Position(i // 7, i % 7))
        
        self.game.check_win_conditions()
        self.assertTrue(self.game.game_over)
        self.assertEqual(self.game.winner, Player.PLAYER1)
    
    def test_deck_functionality(self):
        deck = self.game.decks[Player.PLAYER1]
        initial_count = deck.cards_remaining()
        
        card = deck.draw_card()
        self.assertIsNotNone(card)
        self.assertEqual(deck.cards_remaining(), initial_count - 1)
        self.assertEqual(card.player, Player.PLAYER1)
    
    def test_legal_placements(self):
        p1_state = self.game.player_states[Player.PLAYER1]
        territory_card = Card(CardType.TERRITORY, Player.PLAYER1)
        
        legal_positions = self.game.get_legal_placements(territory_card)
        self.assertGreater(len(legal_positions), 0)
        
        for pos in legal_positions:
            self.assertTrue(self.game.is_valid_placement(pos, territory_card))

class TestAIPlayer(unittest.TestCase):
    
    def setUp(self):
        self.game = TerritoryGame()
        self.ai = AIPlayer(Player.PLAYER2)
    
    def test_ai_can_choose_move(self):
        card, position = self.ai.choose_move(self.game)
        self.assertIsNotNone(card)
        self.assertIsNotNone(position)
        self.assertEqual(card.player, Player.PLAYER2)
    
    def test_ai_chooses_valid_move(self):
        card, position = self.ai.choose_move(self.game)
        if card and position:
            self.assertTrue(self.game.is_valid_placement(position, card))
    
    def test_different_ai_difficulties(self):
        easy_ai = AIPlayer(Player.PLAYER2, "easy")
        medium_ai = AIPlayer(Player.PLAYER2, "medium") 
        hard_ai = AIPlayer(Player.PLAYER2, "hard")
        
        for ai in [easy_ai, medium_ai, hard_ai]:
            card, position = ai.choose_move(self.game)
            self.assertIsNotNone(card)
            self.assertIsNotNone(position)

def run_game_simulation():
    print("Running game simulation...")
    game = TerritoryGame()
    ai1 = AIPlayer(Player.PLAYER1, "medium")
    ai2 = AIPlayer(Player.PLAYER2, "medium")
    
    turn_count = 0
    max_turns = 100
    
    while not game.game_over and turn_count < max_turns:
        current_ai = ai1 if game.current_player == Player.PLAYER1 else ai2
        card, position = current_ai.choose_move(game)
        
        if card and position:
            success = game.play_turn(card, position)
            if success:
                turn_count += 1
            else:
                print(f"Invalid move attempted by {game.current_player}")
                break
        else:
            print(f"No valid moves for {game.current_player}")
            break
    
    print(f"Game completed in {turn_count} turns")
    if game.winner:
        print(f"Winner: {game.winner}")
    else:
        print("Game ended without a winner")
    
    for player, state in game.player_states.items():
        print(f"{player}: {len(state.controlled_territories)} territories, score: {state.score}")

if __name__ == "__main__":
    print("Running Territory Game Tests...")
    unittest.main(argv=[''], exit=False, verbosity=2)
    
    print("\n" + "="*50)
    run_game_simulation()
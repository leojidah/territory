from territory_game import *
import random
from typing import Dict, Tuple

class AIPlayer:
    def __init__(self, player: Player, difficulty: str = "medium"):
        self.player = player
        self.difficulty = difficulty
    
    def choose_move(self, game: TerritoryGame) -> Tuple[Card, Position]:
        player_state = game.player_states[self.player]
        opponent = Player.PLAYER1 if self.player == Player.PLAYER2 else Player.PLAYER2
        opponent_state = game.player_states[opponent]
        
        best_card = None
        best_position = None
        best_score = -1
        
        for card in player_state.hand:
            legal_positions = game.get_legal_placements(card)
            
            for position in legal_positions:
                score = self._evaluate_move(game, card, position)
                
                if score > best_score:
                    best_score = score
                    best_card = card
                    best_position = position
        
        if best_card and best_position:
            return best_card, best_position
        
        if player_state.hand:
            card = player_state.hand[0]
            legal_positions = game.get_legal_placements(card)
            if legal_positions:
                return card, legal_positions[0]
        
        return None, None
    
    def _evaluate_move(self, game: TerritoryGame, card: Card, position: Position) -> float:
        score = 0.0
        
        score += self._evaluate_territory_expansion(game, card, position)
        score += self._evaluate_strategic_value(game, card, position)
        score += self._evaluate_blocking_opponent(game, card, position)
        score += self._evaluate_scoring_potential(game, card, position)
        
        if self.difficulty == "easy":
            score += random.uniform(-2, 2)
        elif self.difficulty == "hard":
            score *= 1.5
        
        return score
    
    def _evaluate_territory_expansion(self, game: TerritoryGame, card: Card, position: Position) -> float:
        player_state = game.player_states[self.player]
        adjacent_positions = game.board.get_adjacent_positions(position)
        
        expansion_value = 0.0
        for adj_pos in adjacent_positions:
            tile = game.board.get_tile(adj_pos)
            if tile and tile.is_empty():
                expansion_value += 0.5
            elif tile and tile.is_controlled_by(self.player):
                expansion_value += 0.2
        
        if card.card_type == CardType.TERRITORY:
            expansion_value *= 1.2
        
        return expansion_value
    
    def _evaluate_strategic_value(self, game: TerritoryGame, card: Card, position: Position) -> float:
        strategic_value = 0.0
        
        if card.card_type == CardType.FORTRESS:
            strategic_value += 2.0
            if self._is_defensive_position(game, position):
                strategic_value += 1.5
        
        elif card.card_type == CardType.BRIDGE:
            strategic_value += 1.5
            if self._creates_connection(game, position):
                strategic_value += 2.0
        
        elif card.card_type == CardType.CROWN:
            connected_territories = len(game._get_connected_territories(position, self.player))
            strategic_value += connected_territories * 0.8
        
        center_distance = abs(position.row - 3) + abs(position.col - 3)
        strategic_value += (7 - center_distance) * 0.1
        
        return strategic_value
    
    def _evaluate_blocking_opponent(self, game: TerritoryGame, card: Card, position: Position) -> float:
        opponent = Player.PLAYER1 if self.player == Player.PLAYER2 else Player.PLAYER2
        opponent_state = game.player_states[opponent]
        
        blocking_value = 0.0
        adjacent_positions = game.board.get_adjacent_positions(position)
        
        for adj_pos in adjacent_positions:
            if adj_pos in opponent_state.controlled_territories:
                blocking_value += 1.0
        
        if card.card_type == CardType.FORTRESS:
            blocking_value *= 1.5
        
        return blocking_value
    
    def _evaluate_scoring_potential(self, game: TerritoryGame, card: Card, position: Position) -> float:
        player_state = game.player_states[self.player]
        current_territories = len(player_state.controlled_territories)
        
        scoring_value = 0.0
        
        if current_territories > 20:
            scoring_value += 3.0
        
        if card.card_type == CardType.CROWN:
            connected_count = len(game._get_connected_territories(position, self.player))
            scoring_value += connected_count * 1.5
        
        return scoring_value
    
    def _is_defensive_position(self, game: TerritoryGame, position: Position) -> bool:
        opponent = Player.PLAYER1 if self.player == Player.PLAYER2 else Player.PLAYER2
        opponent_state = game.player_states[opponent]
        
        adjacent_positions = game.board.get_adjacent_positions(position)
        for adj_pos in adjacent_positions:
            if adj_pos in opponent_state.controlled_territories:
                return True
        return False
    
    def _creates_connection(self, game: TerritoryGame, position: Position) -> bool:
        player_state = game.player_states[self.player]
        adjacent_positions = game.board.get_adjacent_positions(position)
        
        controlled_adjacent = []
        for adj_pos in adjacent_positions:
            if adj_pos in player_state.controlled_territories:
                controlled_adjacent.append(adj_pos)
        
        if len(controlled_adjacent) >= 2:
            territory_groups = []
            for pos in controlled_adjacent:
                connected = game._get_connected_territories(pos, self.player)
                if connected not in territory_groups:
                    territory_groups.append(connected)
            
            return len(territory_groups) > 1
        
        return False

class GameWithAI:
    def __init__(self, ai_difficulty: str = "medium"):
        self.game = TerritoryGame()
        self.ai = AIPlayer(Player.PLAYER2, ai_difficulty)
    
    def play_ai_turn(self) -> bool:
        if self.game.current_player != Player.PLAYER2:
            return False
        
        card, position = self.ai.choose_move(self.game)
        if card and position:
            return self.game.play_turn(card, position)
        return False
    
    def is_ai_turn(self) -> bool:
        return self.game.current_player == Player.PLAYER2
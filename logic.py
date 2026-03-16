import math

# Glicko-2 Constants (Standard scale: 173.7178)
SCALE = 173.7178

class PoolPlayer:
    def __init__(self, name, rating=1500, rd=350, vol=0.06):
        self.name = name
        self.mu = (rating - 1500) / SCALE
        self.phi = rd / SCALE
        self.sigma = vol

    def get_display_rating(self):
        return round((self.mu * SCALE) + 1500)

    def get_display_rd(self):
        return round(self.phi * SCALE)

def g_func(phi):
    return 1.0 / math.sqrt(1.0 + 3.0 * phi**2 / (math.pi**2))

def e_func(mu, mu_j, phi_j):
    return 1.0 / (1.0 + math.exp(-g_func(phi_j) * (mu - mu_j)))

def record_match(winner, loser, game_type):
    # Game weightings: 10-ball is hardest (1.2x), 8-ball is easiest (0.8x)
    multipliers = {"8-ball": 0.8, "9-ball": 1.0, "10-ball": 1.2}
    m = multipliers.get(game_type, 1.0)

    # Simplified Glicko-2 calculation for instant updates
    g_phi_loser = g_func(loser.phi)
    e_win = e_func(winner.mu, loser.mu, loser.phi)
    v = 1.0 / (g_phi_loser**2 * e_win * (1 - e_win))
    
    # Update Winner
    winner.phi = 1.0 / math.sqrt(1.0 / winner.phi**2 + 1.0 / v)
    winner.mu += (winner.phi**2 * (g_phi_loser * (1 - e_win))) * m
    
    # Update Loser
    g_phi_winner = g_func(winner.phi)
    e_loss = e_func(loser.mu, winner.mu, winner.phi)
    v_l = 1.0 / (g_phi_winner**2 * e_loss * (1 - e_loss))
    loser.phi = 1.0 / math.sqrt(1.0 / loser.phi**2 + 1.0 / v_l)
    loser.mu += (loser.phi**2 * (g_phi_winner * (0 - e_loss))) * m

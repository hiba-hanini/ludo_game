import game.config as config, game.rules as rules_mod, game.states as states_mod
import game.states_optim as states_optim_mod, game.actions as actions_mod
import mdp.rewards as rewards_mod

def configure(F, n):
    for mod in (config, rules_mod, states_mod, states_optim_mod, actions_mod, rewards_mod):
        if hasattr(mod, "FINAL_POSITION"): mod.FINAL_POSITION = F
        if hasattr(mod, "NUMBER_OF_TOKENS"): mod.NUMBER_OF_TOKENS = n

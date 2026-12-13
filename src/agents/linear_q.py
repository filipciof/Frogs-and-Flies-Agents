import numpy as np
import random

class LinearQLearningAgent:
    def __init__(self, action_size, feature_size, alpha, epsilon, discount):
        self.action_size = action_size
        self.feature_size = feature_size

        self.alpha = alpha
        self.epsilon = epsilon
        self.discount = discount

        self.weights = np.zeros((action_size, feature_size))
        self.bias = np.zeros(action_size)

    def get_qvalue(self, state, action):
        return self.weights[action] @ state + self.bias[action]

    def get_value(self, state):
        possible_actions = [a for a in range(self.action_size)]

        q_values = [self.get_qvalue(state, action) for action in possible_actions]
        max_value = max(q_values)

        return max_value

    def update(self, state, action, reward, next_state):
        gamma = self.discount
        learning_rate = self.alpha / (1 + state @ state)

        target = reward + gamma * self.get_value(next_state)
        delta = target - self.get_qvalue(state, action)

        self.weights[action] += learning_rate * delta * state
        self.bias[action] += learning_rate * delta

    def get_best_action(self, state):
        possible_actions = [a for a in range(self.action_size)]

        q_values = [self.get_qvalue(state, action) for action in possible_actions]
        max_value = max(q_values)
        keys = [key for key, value in enumerate(q_values) if value == max_value]
        best_action = possible_actions[random.choice(keys)]

        return best_action

    def get_action(self, state):
        possible_actions = [a for a in range(self.action_size)]

        epsilon = self.epsilon
        
        chosen_action = possible_actions[0]
        is_exploring = random.uniform(0, 1) <= epsilon

        if is_exploring:
            chosen_action = random.choice(possible_actions)
        else:
            chosen_action = self.get_best_action(state)

        return chosen_action

    def turn_off_learning(self):
        self.epsilon = 0
        self.alpha = 0

class TileQLearningAgent(LinearQLearningAgent):

    def get_qvalue(self, state, action):
        return self.weights[action, state].sum()

    def update(self, state, action, reward, next_state, done=False):
        target = reward

        if not done:
            target += self.discount * self.get_value(next_state)

        delta = target - self.get_qvalue(state, action)

        learning_rate = self.alpha / len(state)

        self.weights[action, state] += learning_rate * delta
        
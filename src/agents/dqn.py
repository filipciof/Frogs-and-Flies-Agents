import torch
import numpy as np

import random
from collections import deque

class DQNAgent:
    def __init__(self, action_size, learning_rate, model):
        self.action_size = action_size
        self.memory = deque(maxlen=50_000)
        self.gamma = 0.95    # discount rate
        self.epsilon = 1.0  # exploration rate
        self.epsilon_min = 0.01
        self.epsilon_decay = 0.95
        self.learning_rate = learning_rate
        self.model = model
        self.optimizer = torch.optim.Adam(
            self.model.parameters(), lr=self.learning_rate
        )

    def remember(self, state, action, reward, next_state, done):
        #Function adds information to the memory about last action and its results
        self.memory.append((state, action, reward, next_state, done)) 

    def get_action(self, state):
        """
        Compute the action to take in the current state, including exploration.
        With probability self.epsilon, we should take a random action.
            otherwise - the best policy action (self.get_best_action).

        Note: To pick randomly from a list, use random.choice(list).
              To pick True or False with a given probablity, generate uniform number in [0, 1]
              and compare it with your probability
        """

        #
        # INSERT CODE HERE to get action in a given state (according to epsilon greedy algorithm)
        #        
        
        if random.random() < self.epsilon:
            return random.randrange(self.action_size)

        return self.get_best_action(state)

  
    def get_best_action(self, state):
        """
        Compute the best action to take in a state.
        """

        #
        # INSERT CODE HERE to get best possible action in a given state (remember to break ties randomly)
        #

        device = next(self.model.parameters()).device
        state = torch.as_tensor(
            state, dtype=torch.float32, device=device
        ).unsqueeze(0)  # Add batch dimension

        with torch.no_grad():
            q_values = self.model(state)

        q_values = q_values.squeeze(0)
        best_actions = torch.where(q_values == q_values.max())[0]
        return random.choice(best_actions.tolist())

    def replay(self, batch_size):
        """
        Function learn network using randomly selected actions from the memory. 
        First calculates Q value for the next state and choose action with the biggest value.
        Target value is calculated according to:
                Q(s,a) := (r + gamma * max_a(Q(s', a)))
        except the situation when the next action is the last action, in such case Q(s, a) := r.
        In order to change only those weights responsible for chosing given action, the rest values should be those
        returned by the network for state state.
        The network should be trained on batch_size samples.
        """
        #
        # INSERT CODE HERE to train network
        #
        if len(self.memory) < batch_size:
            return

        batch = random.sample(self.memory, batch_size)
        states, actions, rewards, next_states, dones = zip(*batch)

        device = next(self.model.parameters()).device

        states = torch.as_tensor(
            np.array(states), dtype=torch.float32, device=device
        )
        next_states = torch.as_tensor(
            np.array(next_states), dtype=torch.float32, device=device
        )
        actions = torch.as_tensor(
            actions, dtype=torch.long, device=device
        )
        rewards = torch.as_tensor(
            rewards, dtype=torch.float32, device=device
        )
        dones = torch.as_tensor(
            dones, dtype=torch.bool, device=device
        )

        q_values = self.model(states).gather(
            1, actions.unsqueeze(1)
        ).squeeze(1)

        with torch.no_grad():
            targets = rewards.clone()

            non_terminal = ~dones
            if non_terminal.any():
                next_q_values = self.model(
                    next_states[non_terminal]
                ).max(dim=1).values

                targets[non_terminal] += self.gamma * next_q_values

        loss = torch.nn.functional.mse_loss(q_values, targets)

        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()


    def update_epsilon_value(self):
        #Every each epoch epsilon value should be updated according to equation: 
        #self.epsilon *= self.epsilon_decay, but the updated value shouldn't be lower then epsilon_min value
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)
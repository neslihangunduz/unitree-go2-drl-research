import os
import random
import gymnasium as gym
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim


def set_seed(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


class ActorCritic(nn.Module):
    def __init__(self, obs_dim: int, act_dim: int, hidden_dim: int = 128):
        super().__init__()
        self.actor = nn.Sequential(
            nn.Linear(obs_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, act_dim),
        )
        self.critic = nn.Sequential(
            nn.Linear(obs_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, 1),
        )

    def get_action_and_value(self, obs, action=None):
        logits = self.actor(obs)
        dist = torch.distributions.Categorical(logits=logits)
        if action is None:
            action = dist.sample()
        log_prob = dist.log_prob(action)
        entropy = dist.entropy()
        value = self.critic(obs).squeeze(-1)
        return action, log_prob, entropy, value


def compute_gae(
    rewards,
    values,
    terminateds,
    truncateds,
    bootstrap_value,
    gamma=0.99,
    gae_lambda=0.95,
):
    # Yalnizca gercek sonlanmalar (terminated) deger aktarimini sifirlar;
    # truncated durumlarinda son gozlemin bootstrap degeri kullanilir.
    n_steps = len(rewards)
    advantages = np.zeros(n_steps, dtype=np.float32)
    gae = 0.0
    for t in reversed(range(n_steps)):
        next_non_terminal = 1.0 - float(terminateds[t])
        if t == n_steps - 1:
            next_val = bootstrap_value
        else:
            next_val = values[t + 1]
        delta = rewards[t] + gamma * next_val * next_non_terminal - values[t]
        gae = delta + gamma * gae_lambda * next_non_terminal * gae
        advantages[t] = gae
    returns = advantages + values
    return advantages, returns


def train_ppo(
    env_id="CartPole-v1",
    total_timesteps=100_000,
    num_steps=512,
    update_epochs=4,
    num_minibatches=4,
    lr=3e-4,
    gamma=0.99,
    gae_lambda=0.95,
    clip_coef=0.2,
    ent_coef=0.01,
    vf_coef=0.5,
    max_grad_norm=0.5,
    hidden_dim=128,
    seed=42,
    verbose=True,
):
    set_seed(seed)
    env = gym.make(env_id)
    obs_dim = env.observation_space.shape[0]
    act_dim = env.action_space.n

    agent = ActorCritic(obs_dim, act_dim, hidden_dim=hidden_dim)
    optimizer = optim.Adam(agent.parameters(), lr=lr, eps=1e-5)

    obs, _ = env.reset(seed=seed)
    ep_reward = 0.0
    episode_rewards = []
    episode_steps = []

    num_updates = max(1, total_timesteps // num_steps)
    global_step = 0

    for update in range(1, num_updates + 1):
        obs_buf = np.zeros((num_steps, obs_dim), dtype=np.float32)
        act_buf = np.zeros(num_steps, dtype=np.int64)
        logprob_buf = np.zeros(num_steps, dtype=np.float32)
        rew_buf = np.zeros(num_steps, dtype=np.float32)
        term_buf = np.zeros(num_steps, dtype=np.float32)
        trunc_buf = np.zeros(num_steps, dtype=np.float32)
        val_buf = np.zeros(num_steps, dtype=np.float32)

        for step in range(num_steps):
            global_step += 1
            obs_buf[step] = obs
            obs_t = torch.tensor(obs, dtype=torch.float32)
            with torch.no_grad():
                action, log_prob, _, value = agent.get_action_and_value(obs_t)

            next_obs, reward, terminated, truncated, _ = env.step(action.item())
            episode_ended = terminated or truncated

            act_buf[step] = action.item()
            logprob_buf[step] = log_prob.item()
            rew_buf[step] = float(reward)
            term_buf[step] = float(terminated)
            trunc_buf[step] = float(truncated)
            val_buf[step] = value.item()

            obs = next_obs
            ep_reward += float(reward)

            if episode_ended:
                episode_rewards.append(ep_reward)
                episode_steps.append(global_step)
                ep_reward = 0.0
                obs, _ = env.reset()

        with torch.no_grad():
            bootstrap_val = agent.critic(torch.tensor(obs, dtype=torch.float32)).item()

        advantages, returns = compute_gae(
            rew_buf,
            val_buf,
            term_buf,
            trunc_buf,
            bootstrap_val,
            gamma=gamma,
            gae_lambda=gae_lambda,
        )

        b_obs = torch.tensor(obs_buf, dtype=torch.float32)
        b_act = torch.tensor(act_buf, dtype=torch.long)
        b_logprobs = torch.tensor(logprob_buf, dtype=torch.float32)
        b_advantages = torch.tensor(advantages, dtype=torch.float32)
        b_returns = torch.tensor(returns, dtype=torch.float32)

        batch_size = num_steps
        minibatch_size = max(1, batch_size // num_minibatches)
        idxs = np.arange(batch_size)

        for _ in range(update_epochs):
            np.random.shuffle(idxs)
            for start in range(0, batch_size, minibatch_size):
                mb_idx = idxs[start : start + minibatch_size]
                mb_adv = b_advantages[mb_idx]
                mb_adv = (mb_adv - mb_adv.mean()) / (mb_adv.std() + 1e-8)

                _, newlogprob, entropy, newvalue = agent.get_action_and_value(
                    b_obs[mb_idx], b_act[mb_idx]
                )
                ratio = torch.exp(newlogprob - b_logprobs[mb_idx])

                pg_loss1 = -mb_adv * ratio
                pg_loss2 = -mb_adv * torch.clamp(ratio, 1.0 - clip_coef, 1.0 + clip_coef)
                pg_loss = torch.max(pg_loss1, pg_loss2).mean()

                v_loss = 0.5 * ((newvalue - b_returns[mb_idx]) ** 2).mean()
                entropy_loss = entropy.mean()

                loss = pg_loss - ent_coef * entropy_loss + vf_coef * v_loss

                optimizer.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(agent.parameters(), max_grad_norm)
                optimizer.step()

        if verbose and (update % max(1, num_updates // 10) == 0 or update == num_updates):
            last_10 = np.mean(episode_rewards[-10:]) if episode_rewards else 0.0
            print(
                f"[{env_id} | seed={seed}] Adim: {global_step:7d}/{total_timesteps} | "
                f"Bolum: {len(episode_rewards):4d} | Son 10 Bolum Ort.: {last_10:7.2f}"
            )

    env.close()
    return episode_steps, episode_rewards

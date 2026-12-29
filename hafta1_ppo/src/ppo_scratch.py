# -*- coding: utf-8 -*-
"""Tek kaynak PPO modulu (main.py tarafindan ice aktarilir)."""
import random
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
import gymnasium as gym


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


def compute_gae_with_autoreset(
    rewards: np.ndarray,
    values: np.ndarray,
    terminateds: np.ndarray,
    truncateds: np.ndarray,
    last_values: np.ndarray,
    trunc_bootstrap_values: np.ndarray,
    gamma: float = 0.99,
    gae_lambda: float = 0.95,
):
    """
    - GAE birikimi hem terminated hem truncated durumunda kesilir.
    - Bootstrap degeri: terminated ise 0; truncated ise sifirlamadan onceki V(s_son);
      aksi halde V(s_{t+1}) / V(s_T).
    Hem 1D (num_steps,) hem 2D (num_steps, num_envs) dizilerle calisir.
    """
    rewards = np.asarray(rewards, dtype=np.float32)
    values = np.asarray(values, dtype=np.float32)
    terminateds = np.asarray(terminateds, dtype=np.float32)
    truncateds = np.asarray(truncateds, dtype=np.float32)
    trunc_bootstrap_values = np.asarray(trunc_bootstrap_values, dtype=np.float32)

    was_1d = rewards.ndim == 1
    if was_1d:
        rewards = rewards[:, None]
        values = values[:, None]
        terminateds = terminateds[:, None]
        truncateds = truncateds[:, None]
        last_values = np.asarray([last_values], dtype=np.float32)
        trunc_bootstrap_values = trunc_bootstrap_values[:, None]

    num_steps, num_envs = rewards.shape
    advantages = np.zeros((num_steps, num_envs), dtype=np.float32)
    gae = np.zeros(num_envs, dtype=np.float32)

    for t in reversed(range(num_steps)):
        term_t = terminateds[t]
        trunc_t = truncateds[t]
        done_any = np.maximum(term_t, trunc_t)

        if t == num_steps - 1:
            next_val = np.where(trunc_t > 0.0, trunc_bootstrap_values[t], last_values)
        else:
            next_val = np.where(trunc_t > 0.0, trunc_bootstrap_values[t], values[t + 1])

        next_non_terminal_bootstrap = 1.0 - term_t
        delta = rewards[t] + gamma * next_val * next_non_terminal_bootstrap - values[t]

        gae_non_terminal = 1.0 - done_any
        gae = delta + gamma * gae_lambda * gae_non_terminal * gae
        advantages[t] = gae

    returns = advantages + values
    if was_1d:
        return advantages[:, 0], returns[:, 0]
    return advantages, returns


def last_n_episodes_mean(episode_returns, n: int = 20) -> float:
    if not episode_returns:
        return float("nan")
    tail = episode_returns[-n:]
    return float(np.mean(tail))


def train_ppo_single(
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
    verbose=False,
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
        trunc_boot_buf = np.zeros(num_steps, dtype=np.float32)

        for step in range(num_steps):
            global_step += 1
            obs_buf[step] = obs
            obs_t = torch.tensor(obs, dtype=torch.float32)
            with torch.no_grad():
                action, log_prob, _, value = agent.get_action_and_value(obs_t)

            next_obs, reward, terminated, truncated, _ = env.step(action.item())

            act_buf[step] = action.item()
            logprob_buf[step] = log_prob.item()
            rew_buf[step] = float(reward)
            term_buf[step] = float(terminated)
            trunc_buf[step] = float(truncated)
            val_buf[step] = value.item()

            ep_reward += float(reward)

            if truncated and not terminated:
                with torch.no_grad():
                    trunc_boot_buf[step] = agent.critic(
                        torch.tensor(next_obs, dtype=torch.float32)
                    ).item()

            if terminated or truncated:
                episode_rewards.append(ep_reward)
                episode_steps.append(global_step)
                ep_reward = 0.0
                obs, _ = env.reset()
            else:
                obs = next_obs

        with torch.no_grad():
            last_val = np.float32(
                agent.critic(torch.tensor(obs, dtype=torch.float32)).item()
            )

        advantages, returns = compute_gae_with_autoreset(
            rew_buf,
            val_buf,
            term_buf,
            trunc_buf,
            last_val,
            trunc_boot_buf,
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
            last_20 = last_n_episodes_mean(episode_rewards, 20)
            last_20_str = "nan" if np.isnan(last_20) else f"{last_20:7.2f}"
            print(
                f"[{env_id} | seed={seed}] Adim: {global_step:7d}/{total_timesteps}"
                f" | Bolum: {len(episode_rewards):4d} | Son 20 Bolum Ort.: {last_20_str}"
            )

    env.close()
    return episode_steps, episode_rewards

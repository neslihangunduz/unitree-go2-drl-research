import argparse
from src.ppo_scratch import (
    last_n_episodes_mean,
    train_ppo_single,
    train_ppo_vec,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Hafta 1 PPO eğitim giriş noktası")
    parser.add_argument("--mode", choices=["single", "vec"], default="vec")
    parser.add_argument("--env", default="CartPole-v1")
    parser.add_argument("--timesteps", type=int, default=100_000)
    parser.add_argument("--num-envs", type=int, default=4)
    parser.add_argument("--hidden-dim", type=int, default=128)
    parser.add_argument("--gamma", type=float, default=0.99)
    parser.add_argument("--gae-lambda", type=float, default=0.95)
    parser.add_argument("--seeds", type=int, nargs="+", default=[42, 100, 202])
    args = parser.parse_args()

    scores = []
    for seed in args.seeds:
        if args.mode == "vec":
            _, rewards, diag = train_ppo_vec(
                env_id=args.env,
                total_timesteps=args.timesteps,
                num_envs=args.num_envs,
                hidden_dim=args.hidden_dim,
                gamma=args.gamma,
                gae_lambda=args.gae_lambda,
                seed=seed,
                verbose=True,
            )
        else:
            _, rewards, diag = train_ppo_single(
                env_id=args.env,
                total_timesteps=args.timesteps,
                hidden_dim=args.hidden_dim,
                gamma=args.gamma,
                gae_lambda=args.gae_lambda,
                seed=seed,
                verbose=True,
            )
        mean_20 = last_n_episodes_mean(rewards, 20)
        scores.append(mean_20)
        print(f"seed={seed} | son_20_ort={mean_20:.2f} | diag={diag}")

    import numpy as np
    print(f"GENEL ({args.mode}, {args.env}): {np.mean(scores):.2f} ± {np.std(scores):.2f}")


if __name__ == "__main__":
    main()


import os
from environment.vanet_env import VANETEnvironment


def run_monte_carlo(num_runs=5, steps_per_run=30):

    print("\n====================================")
    print("MONTE CARLO SIMULATION")
    print("====================================")

    for run in range(1, num_runs + 1):

        print(f"\nStarting Run {run}/{num_runs}")

        env = VANETEnvironment(
            vehicle_count=100,
            communication_range=200.0,
            seed=run * 11,
            malicious_rate=20,
            attack_type="random",
            output_dir=f"results/monte_carlo/run_{run}"
        )

        # Initialize vehicles, RSUs, network and attacks
        env.initialize()

        # Execute simulation
        env.run(total_steps=steps_per_run)

        print(f"Run {run} completed!")

    print("\nMonte Carlo Simulation Complete!")


if __name__ == "__main__":

    run_monte_carlo(
        num_runs=5,
        steps_per_run=30
    )

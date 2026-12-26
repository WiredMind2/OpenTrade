### Scenario: repo_default

| Strategy | Period | Return | Sharpe (daily, rf=0) | Max DD | Trades | CPU (s) | Wall (s) |
|---|---|---:|---:|---:|---:|---:|---:|
| charter_execution_model | full | -19.4% | -0.55 | 22.5% | 196 | 39.7 | 44.0 |
| charter_execution_model | first_half | -1.0% | -0.00 | 10.7% | 112 | 20.0 | 21.2 |
| charter_execution_model | second_half | -19.5% | -1.50 | 20.4% | 88 | 18.8 | 21.9 |
| concordance_regime_synthesis | full | -74.2% | -1.78 | 74.3% | 1443 | 143.5 | 161.0 |
| concordance_regime_synthesis | first_half | -41.1% | -1.27 | 42.5% | 697 | 73.5 | 95.3 |
| concordance_regime_synthesis | second_half | -55.4% | -2.33 | 57.2% | 756 | 72.2 | 100.3 |
| cross_sectional_ls | full | -54.7% | -2.92 | 54.8% | 741 | 3.5 | 4.3 |
| cross_sectional_ls | first_half | -30.3% | -2.79 | 30.3% | 377 | 1.7 | 2.0 |
| cross_sectional_ls | second_half | -35.3% | -3.08 | 36.6% | 387 | 1.8 | 1.9 |
| macd | full | -14.4% | -0.42 | 16.2% | 92 | 3.2 | 6.9 |
| macd | first_half | -4.9% | -0.25 | 13.9% | 50 | 1.7 | 2.8 |
| macd | second_half | -9.2% | -0.54 | 16.1% | 43 | 1.6 | 1.7 |
| mean_reversion | full | -3.2% | -0.20 | 5.6% | 129 | 2.7 | 2.7 |
| mean_reversion | first_half | -1.9% | -0.23 | 5.6% | 64 | 1.3 | 1.4 |
| mean_reversion | second_half | -1.3% | -0.17 | 4.2% | 65 | 1.4 | 1.5 |
| moving_average | full | +37.3% | 0.60 | 14.7% | 174 | 2.4 | 2.6 |
| moving_average | first_half | +34.4% | 0.94 | 14.7% | 85 | 1.3 | 1.5 |
| moving_average | second_half | +1.9% | 0.13 | 12.0% | 93 | 1.3 | 2.2 |
| pairs_trading | full | -0.0% | -0.01 | 0.4% | 14 | 2.6 | 2.8 |
| pairs_trading | first_half | -0.2% | -0.36 | 0.4% | 4 | 1.3 | 1.4 |
| pairs_trading | second_half | +0.2% | 0.25 | 0.4% | 10 | 1.3 | 1.4 |
| rl_directional | full | -55.5% | -6.44 | 55.5% | 2211 | 5.7 | 7.4 |
| rl_directional | first_half | -32.6% | -6.17 | 32.6% | 1209 | 3.0 | 3.5 |
| rl_directional | second_half | -28.7% | -7.10 | 28.9% | 1219 | 2.8 | 3.0 |
| rl_portfolio_allocator | full | +72.5% | 0.52 | 50.0% | 7 | 6.4 | 7.5 |
| rl_portfolio_allocator | first_half | +31.4% | 0.50 | 50.0% | 7 | 3.6 | 3.8 |
| rl_portfolio_allocator | second_half | +27.9% | 0.50 | 30.0% | 7 | 3.5 | 3.6 |
| sentiment_ml | skipped: requires trained models and news predictions (no price-only run possible) | | | | | | |
| strategy_432_donchian | full | +61.0% | 0.50 | 32.9% | 31 | 5.4 | 5.7 |
| strategy_432_donchian | first_half | +41.5% | 0.66 | 32.9% | 15 | 2.6 | 2.9 |
| strategy_432_donchian | second_half | +13.1% | 0.32 | 21.9% | 17 | 2.8 | 3.0 |
| ts_momentum | full | -32.6% | -2.44 | 32.7% | 1000 | 3.8 | 4.1 |
| ts_momentum | first_half | -12.5% | -1.56 | 12.7% | 530 | 2.0 | 2.1 |
| ts_momentum | second_half | -23.3% | -3.46 | 23.9% | 501 | 2.1 | 2.3 |
| volatility_targeting | full | -9.3% | -0.81 | 11.1% | 905 | 3.2 | 4.3 |
| volatility_targeting | first_half | -2.1% | -0.31 | 5.0% | 466 | 1.6 | 1.7 |
| volatility_targeting | second_half | -7.7% | -1.54 | 8.5% | 497 | 1.8 | 2.0 |
| equal-weight buy and hold (no costs) | full | +112.1% | 0.63 | 49.0% | n/a | n/a | n/a |
| equal-weight buy and hold (no costs) | first_half | +57.5% | 0.72 | 49.0% | n/a | n/a | n/a |
| equal-weight buy and hold (no costs) | second_half | +44.0% | 0.66 | 32.2% | n/a | n/a | n/a |

### Scenario: low_cost

| Strategy | Period | Return | Sharpe (daily, rf=0) | Max DD | Trades | CPU (s) | Wall (s) |
|---|---|---:|---:|---:|---:|---:|---:|
| charter_execution_model | full | -6.7% | -0.15 | 15.3% | 196 | 39.2 | 46.6 |
| charter_execution_model | first_half | +7.4% | 0.37 | 8.9% | 112 | 19.3 | 22.0 |
| charter_execution_model | second_half | -14.2% | -1.05 | 15.4% | 88 | 19.9 | 20.4 |
| concordance_regime_synthesis | full | -26.1% | -0.34 | 34.2% | 1443 | 139.9 | 171.1 |
| concordance_regime_synthesis | first_half | -1.4% | 0.04 | 18.2% | 697 | 71.6 | 122.8 |
| concordance_regime_synthesis | second_half | -22.5% | -0.69 | 26.0% | 756 | 72.1 | 82.9 |
| cross_sectional_ls | full | -22.0% | -0.92 | 22.7% | 741 | 3.6 | 8.8 |
| cross_sectional_ls | first_half | -8.9% | -0.72 | 10.3% | 377 | 2.4 | 6.3 |
| cross_sectional_ls | second_half | -15.0% | -1.14 | 19.8% | 387 | 1.9 | 3.6 |
| macd | full | -5.6% | -0.13 | 12.3% | 92 | 3.0 | 3.1 |
| macd | first_half | -0.3% | 0.02 | 11.1% | 50 | 1.5 | 1.6 |
| macd | second_half | -4.6% | -0.25 | 12.4% | 43 | 1.7 | 1.8 |
| mean_reversion | full | +3.2% | 0.22 | 4.5% | 129 | 2.8 | 4.1 |
| mean_reversion | first_half | +1.2% | 0.16 | 4.5% | 64 | 1.4 | 1.8 |
| mean_reversion | second_half | +1.9% | 0.28 | 3.6% | 65 | 1.3 | 1.4 |
| moving_average | full | +52.3% | 0.78 | 12.7% | 174 | 2.6 | 3.5 |
| moving_average | first_half | +40.9% | 1.09 | 12.7% | 85 | 1.5 | 1.7 |
| moving_average | second_half | +8.0% | 0.39 | 11.1% | 93 | 1.3 | 1.3 |
| pairs_trading | full | +0.5% | 0.40 | 0.4% | 14 | 2.4 | 2.6 |
| pairs_trading | first_half | -0.1% | -0.10 | 0.4% | 4 | 1.3 | 1.4 |
| pairs_trading | second_half | +0.5% | 0.77 | 0.2% | 10 | 1.4 | 1.4 |
| rl_directional | full | -20.7% | -1.82 | 21.4% | 2211 | 5.4 | 5.7 |
| rl_directional | first_half | -9.6% | -1.56 | 12.4% | 1209 | 2.6 | 3.0 |
| rl_directional | second_half | -7.0% | -1.52 | 8.4% | 1219 | 3.0 | 3.2 |
| rl_portfolio_allocator | full | +103.7% | 0.63 | 49.0% | 7 | 6.1 | 6.6 |
| rl_portfolio_allocator | first_half | +39.9% | 0.58 | 49.0% | 7 | 3.3 | 3.5 |
| rl_portfolio_allocator | second_half | +40.0% | 0.64 | 29.3% | 7 | 3.2 | 3.4 |
| sentiment_ml | skipped: requires trained models and news predictions (no price-only run possible) | | | | | | |
| strategy_432_donchian | full | +99.8% | 0.67 | 31.3% | 31 | 5.4 | 5.7 |
| strategy_432_donchian | first_half | +55.8% | 0.81 | 31.3% | 15 | 2.7 | 2.9 |
| strategy_432_donchian | second_half | +27.4% | 0.51 | 20.5% | 17 | 3.0 | 3.2 |
| ts_momentum | full | -8.7% | -0.55 | 12.2% | 1000 | 3.9 | 4.0 |
| ts_momentum | first_half | +2.6% | 0.31 | 4.6% | 530 | 2.2 | 2.3 |
| ts_momentum | second_half | -11.0% | -1.53 | 12.3% | 501 | 2.0 | 2.2 |
| volatility_targeting | full | -1.3% | -0.10 | 5.6% | 905 | 2.9 | 3.1 |
| volatility_targeting | first_half | +2.3% | 0.37 | 3.8% | 466 | 1.7 | 1.7 |
| volatility_targeting | second_half | -3.8% | -0.73 | 4.5% | 497 | 1.8 | 1.9 |
| equal-weight buy and hold (no costs) | full | +112.1% | 0.63 | 49.0% | n/a | n/a | n/a |
| equal-weight buy and hold (no costs) | first_half | +57.5% | 0.72 | 49.0% | n/a | n/a | n/a |
| equal-weight buy and hold (no costs) | second_half | +44.0% | 0.66 | 32.2% | n/a | n/a | n/a |

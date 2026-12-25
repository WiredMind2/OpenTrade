### Scenario: repo_default

| Strategy | Period | Return | Sharpe (daily, rf=0) | Max DD | Trades | CPU (s) | Wall (s) |
|---|---|---:|---:|---:|---:|---:|---:|
| charter_execution_model | full | -12.7% | -0.39 | 22.6% | 172 | 17.1 | 17.3 |
| charter_execution_model | first_half | +7.4% | 0.45 | 10.6% | 88 | 7.4 | 7.5 |
| charter_execution_model | second_half | -13.4% | -1.13 | 16.3% | 66 | 7.2 | 7.3 |
| concordance_regime_synthesis | full | -67.5% | -1.53 | 69.9% | 1341 | 66.0 | 66.6 |
| concordance_regime_synthesis | first_half | -25.3% | -0.73 | 32.2% | 595 | 30.9 | 31.3 |
| concordance_regime_synthesis | second_half | -49.1% | -2.03 | 49.4% | 671 | 38.9 | 40.1 |
| cross_sectional_ls | full | -56.2% | -2.92 | 54.8% | 741 | 1.1 | 1.2 |
| cross_sectional_ls | first_half | -32.6% | -2.79 | 30.3% | 377 | 0.7 | 0.7 |
| cross_sectional_ls | second_half | -36.6% | -3.08 | 36.6% | 387 | 0.6 | 0.6 |
| macd | full | -6.0% | -0.17 | 16.2% | 80 | 1.0 | 1.0 |
| macd | first_half | +4.5% | 0.36 | 10.9% | 38 | 0.4 | 0.5 |
| macd | second_half | -17.4% | -1.53 | 18.0% | 41 | 0.5 | 0.5 |
| mean_reversion | full | -1.6% | -0.20 | 5.6% | 129 | 1.5 | 1.5 |
| mean_reversion | first_half | -0.2% | -0.23 | 5.6% | 64 | 0.8 | 0.8 |
| mean_reversion | second_half | -1.3% | -0.17 | 4.2% | 65 | 0.7 | 0.7 |
| moving_average | full | +37.3% | 0.60 | 14.7% | 174 | 1.2 | 1.3 |
| moving_average | first_half | +34.4% | 0.94 | 14.7% | 85 | 0.7 | 0.8 |
| moving_average | second_half | +4.2% | 0.13 | 12.0% | 93 | 0.7 | 0.7 |
| pairs_trading | full | -0.0% | -0.01 | 0.4% | 14 | 1.3 | 1.3 |
| pairs_trading | first_half | -0.2% | -0.36 | 0.4% | 4 | 0.7 | 0.7 |
| pairs_trading | second_half | +0.2% | 0.25 | 0.4% | 10 | 0.7 | 0.7 |
| rl_directional | full | -56.1% | -6.44 | 55.5% | 2211 | 2.9 | 3.0 |
| rl_directional | first_half | -33.6% | -6.17 | 32.6% | 1209 | 1.3 | 1.3 |
| rl_directional | second_half | -29.4% | -7.10 | 28.9% | 1219 | 1.2 | 1.3 |
| rl_portfolio_allocator | full | +72.5% | 0.52 | 50.0% | 7 | 2.6 | 2.6 |
| rl_portfolio_allocator | first_half | +31.4% | 0.50 | 50.0% | 7 | 1.2 | 1.3 |
| rl_portfolio_allocator | second_half | +27.9% | 0.50 | 30.0% | 7 | 1.4 | 1.4 |
| sentiment_ml | skipped: requires trained models and news predictions (no price-only run possible) | | | | | | |
| strategy_432_donchian | full | +69.8% | 0.50 | 32.9% | 31 | 2.4 | 2.5 |
| strategy_432_donchian | first_half | +49.2% | 0.66 | 32.9% | 15 | 1.2 | 1.2 |
| strategy_432_donchian | second_half | +12.7% | 0.32 | 21.9% | 17 | 1.2 | 1.3 |
| ts_momentum | full | -33.5% | -2.44 | 32.7% | 1000 | 1.7 | 1.7 |
| ts_momentum | first_half | -13.7% | -1.56 | 12.7% | 530 | 0.9 | 0.9 |
| ts_momentum | second_half | -23.7% | -3.46 | 23.9% | 501 | 0.8 | 0.8 |
| volatility_targeting | full | -10.2% | -0.81 | 11.1% | 905 | 1.2 | 1.2 |
| volatility_targeting | first_half | -3.1% | -0.31 | 5.0% | 466 | 0.8 | 0.8 |
| volatility_targeting | second_half | -7.8% | -1.54 | 8.5% | 497 | 0.6 | 0.7 |
| equal-weight buy and hold (no costs) | full | +112.1% | 0.63 | 49.0% | n/a | n/a | n/a |
| equal-weight buy and hold (no costs) | first_half | +57.5% | 0.72 | 49.0% | n/a | n/a | n/a |
| equal-weight buy and hold (no costs) | second_half | +44.0% | 0.66 | 32.2% | n/a | n/a | n/a |

### Scenario: low_cost

| Strategy | Period | Return | Sharpe (daily, rf=0) | Max DD | Trades | CPU (s) | Wall (s) |
|---|---|---:|---:|---:|---:|---:|---:|
| charter_execution_model | full | -0.6% | 0.01 | 15.4% | 172 | 16.7 | 16.9 |
| charter_execution_model | first_half | +14.4% | 0.81 | 8.9% | 88 | 7.3 | 7.4 |
| charter_execution_model | second_half | -9.0% | -0.73 | 13.5% | 66 | 7.2 | 7.2 |
| concordance_regime_synthesis | full | -12.4% | -0.12 | 34.1% | 1341 | 64.2 | 64.8 |
| concordance_regime_synthesis | first_half | +16.7% | 0.50 | 18.2% | 595 | 29.8 | 30.0 |
| concordance_regime_synthesis | second_half | -15.9% | -0.47 | 25.5% | 671 | 29.8 | 30.2 |
| cross_sectional_ls | full | -23.0% | -0.92 | 22.7% | 741 | 1.2 | 1.2 |
| cross_sectional_ls | first_half | -10.0% | -0.72 | 10.3% | 377 | 0.6 | 0.6 |
| cross_sectional_ls | second_half | -15.2% | -1.14 | 19.8% | 387 | 0.6 | 0.6 |
| macd | full | +3.2% | 0.14 | 12.3% | 80 | 0.9 | 0.9 |
| macd | first_half | +8.9% | 0.67 | 9.2% | 38 | 0.5 | 0.5 |
| macd | second_half | -13.2% | -1.14 | 13.9% | 41 | 0.6 | 0.6 |
| mean_reversion | full | +5.2% | 0.22 | 4.5% | 129 | 1.4 | 1.5 |
| mean_reversion | first_half | +3.2% | 0.16 | 4.5% | 64 | 0.7 | 0.7 |
| mean_reversion | second_half | +1.9% | 0.28 | 3.6% | 65 | 0.7 | 0.7 |
| moving_average | full | +52.4% | 0.78 | 12.7% | 174 | 1.3 | 1.3 |
| moving_average | first_half | +41.0% | 1.09 | 12.7% | 85 | 0.6 | 0.6 |
| moving_average | second_half | +10.6% | 0.39 | 11.1% | 93 | 0.6 | 0.7 |
| pairs_trading | full | +0.5% | 0.40 | 0.4% | 14 | 1.2 | 1.2 |
| pairs_trading | first_half | -0.1% | -0.10 | 0.4% | 4 | 0.7 | 0.7 |
| pairs_trading | second_half | +0.5% | 0.77 | 0.2% | 10 | 0.7 | 0.7 |
| rl_directional | full | -21.0% | -1.82 | 21.4% | 2211 | 2.2 | 2.2 |
| rl_directional | first_half | -10.0% | -1.56 | 12.4% | 1209 | 1.2 | 1.2 |
| rl_directional | second_half | -7.3% | -1.52 | 8.4% | 1219 | 1.2 | 1.2 |
| rl_portfolio_allocator | full | +103.7% | 0.63 | 49.0% | 7 | 2.5 | 2.6 |
| rl_portfolio_allocator | first_half | +39.9% | 0.58 | 49.0% | 7 | 1.3 | 1.4 |
| rl_portfolio_allocator | second_half | +40.0% | 0.64 | 29.3% | 7 | 1.3 | 1.3 |
| sentiment_ml | skipped: requires trained models and news predictions (no price-only run possible) | | | | | | |
| strategy_432_donchian | full | +112.1% | 0.67 | 31.3% | 31 | 2.4 | 2.5 |
| strategy_432_donchian | first_half | +65.4% | 0.81 | 31.3% | 15 | 1.2 | 1.2 |
| strategy_432_donchian | second_half | +27.5% | 0.51 | 20.5% | 17 | 1.3 | 1.3 |
| ts_momentum | full | -8.9% | -0.55 | 12.2% | 1000 | 1.7 | 1.7 |
| ts_momentum | first_half | +2.3% | 0.31 | 4.6% | 530 | 0.8 | 0.8 |
| ts_momentum | second_half | -10.7% | -1.53 | 12.3% | 501 | 0.9 | 0.9 |
| volatility_targeting | full | -1.7% | -0.10 | 5.6% | 905 | 1.2 | 1.2 |
| volatility_targeting | first_half | +2.0% | 0.37 | 3.8% | 466 | 0.7 | 0.7 |
| volatility_targeting | second_half | -3.3% | -0.73 | 4.5% | 497 | 0.8 | 0.8 |
| equal-weight buy and hold (no costs) | full | +112.1% | 0.63 | 49.0% | n/a | n/a | n/a |
| equal-weight buy and hold (no costs) | first_half | +57.5% | 0.72 | 49.0% | n/a | n/a | n/a |
| equal-weight buy and hold (no costs) | second_half | +44.0% | 0.66 | 32.2% | n/a | n/a | n/a |

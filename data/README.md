# Data

The training data and the test tokens are published on the competition's
[Data page](https://www.kaggle.com/competitions/memecoins-pump-or-dump/data).

`solution/<day>.csv` is the ground truth used to score that test day:

| column | meaning |
|---|---|
| `mint` | token address |
| `max_x` | highest sustained price multiple within one hour after entry |
| `final_x` | price multiple one hour after entry |
| `Usage` | Kaggle leaderboard split, not used for the final |

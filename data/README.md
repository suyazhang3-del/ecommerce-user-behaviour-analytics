# Data

The original company dataset is not distributed in this repository.

Run the synthetic data generator:

```bash
python src/generate_demo_data.py
```

It creates `data/demo_user_behavior.csv` with the schema below:

| Column | Description |
|---|---|
| `user_id` | Synthetic user identifier |
| `product_id` | Synthetic product identifier |
| `category` | Synthetic category identifier |
| `be_type` | Behaviour type: `pv`, `fav`, `cart`, or `buy` |
| `create_time` | Unix timestamp |

The demonstration data is designed only to exercise the code. It is not a reconstruction of confidential records and should not be used to claim the original project's exact results.


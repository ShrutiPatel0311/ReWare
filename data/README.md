# Data

## `styles.csv`: Fashion Product Images (Small), product metadata

| | |
|---|---|
| **Source** | Param Aggarwal, *Fashion Product Images (Small)*, Kaggle: https://www.kaggle.com/datasets/paramaggarwal/fashion-product-images-small |
| **License** | MIT, as listed for this dataset in public dataset catalogs (e.g. [Innovatiana](https://www.innovatiana.com/en/datasets/fashion-product-images-small)). MIT allows redistribution with attribution. |
| **What's included here** | Only the metadata file `styles.csv` (4.1 MB). The product images (`images/<id>.jpg`) are **not** included; download them from Kaggle if needed. |
| **Real or synthetic** | Real, public data. It contains no personal or confidential information (product listings only). |
| **Downloaded** | 2026-11-20 |

### Contents

- **44,446 rows**, one per product. Each `id` matches an image `<id>.jpg` in the Kaggle download.
- **Columns:** `id, gender, masterCategory, subCategory, articleType, baseColour, season, year, usage, productDisplayName`
- **masterCategory (7):** Apparel 21,400 · Accessories 11,289 · Footwear 9,222 · Personal Care 2,404 · Free Items 105 · Sporting Goods 25 · Home 1
- **articleType (143):** led by Tshirts 7,070, Shirts 3,217, Casual Shoes 2,846, Watches 2,542, Sports Shoes 2,036
- **baseColour (47):** led by Black 9,732, White 5,540, Blue 4,922, Brown 3,494, Grey 2,741
- **usage:** Casual 34,414 · Sports 4,025 · Ethnic 3,208 · Formal 2,359 · NA 316 · a few Smart Casual, Party, Travel

### Known quirks

- 22 rows have extra commas in `productDisplayName`, so a strict CSV loader fails. The evaluation script uses `pd.read_csv(..., on_bad_lines="skip")`, which loads 44,424 rows.
- Labels are heavily imbalanced (about 3 in 4 items are Casual), which is why we report macro-F1 alongside accuracy.

### How ReWear uses it

`productDisplayName` (e.g. "Turtle Check Men Navy Blue Shirt") is the input. `articleType`, `baseColour` and `usage` are the targets for the category, colour and occasion tags that the Resell Studio needs. See [`../evaluation/`](../evaluation/).

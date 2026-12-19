# Dataset access and redistribution

The privately inspected fraud_oracle.csv has 15,420 rows, 33 columns, 14,497 genuine and 923 reported-fraud labels. Year contains 1994–1996. The source SHA256 is `8b6aa59764ef4f8b058598d3e8f325ef3623f52f4b1cd4ef946baebb5ccfa9a6`.

No verified upstream licence or authoritative acquisition URL is present in the supplied archive. Public downloadability is not treated as a redistribution licence. Consequently the raw CSV, raw train/validation/test splits, per-record predictions/labels, resampled matrices and local case explanations are not published. Notebook outputs are cleared; all cell source code remains intact. Aggregate summaries and charts are included.

Obtain the canonical file from the original project owner or an authoritative distributor with permission for your intended use. Confirm the licence and attribution terms yourself; do not assume an arbitrary mirror has the same content or rights. Place the lawfully obtained CSV only in a private reconstructed workspace (see ../../training/README.md), verify its hash, and never commit it. Dataset restrictions are separate from the repository's software MIT licence.

The original data dictionary and feature decisions are available under ../results/original/01_Dataset_Audit_EDA/data_dictionary.csv and ../results/original/02_Preprocessing/. Numeric-looking codes are categorical; PolicyNumber, FraudFound_P, RepNumber and NumberOfSuppliments are excluded from the model input. Missing CSV cells and semantically questionable values are different concerns.

The earlier repository provides an unverified Kaggle acquisition lead; see [acquisition instructions](acquisition_instructions/README.md). This does not establish redistribution permission.

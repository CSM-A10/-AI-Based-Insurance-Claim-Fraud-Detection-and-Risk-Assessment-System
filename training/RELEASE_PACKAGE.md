# Sanitized training-source distribution

The original25.55MB ZIP contains data/row-level derivatives with unverified redistribution rights, so it must not be uploaded unchanged. The original is retained privately. A reproducible public-source ZIP can be built with `python scripts/packaging/build_training_archive.py /private/path/Insurance_Fraud_Research_Source.zip` from the repository root. It includes original notebook code, aggregate results, configurations, model packages and instructions; raw data, row outputs, checkpoints and credentials are excluded.

GitHub Releases are suitable for an approved sanitized archive, preserving a SHA256 manifest and linking to the source commit. No Release asset is claimed published merely because a local archive was generated. The repository itself can be downloaded/cloned for the same source. Obtain the dataset lawfully and reconstruct the original paths using training/scripts/prepare_workspace.py before training.

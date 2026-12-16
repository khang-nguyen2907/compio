# How to setup a research project 
You start with a baseline paper or any reference that you want to use to build your research.

## 1. Create a initial project folder
```
my-project/
└── sources/
    ├── baseline/
    │   ├── paper.pdf
    │   └── code/
    └── references/
        └── <paper-id>/
            ├── paper.pdf
            └── code/        # if possible
```
After that, start a Master at the project root and say: 
```
Set up this repository as a new research project.

The baseline paper and its original code are in `sources/baseline/`.
A separate reference paper and its accompanying code are in
`sources/references/<paper-id>/`.

Treat all source materials as read-only.

Register the baseline as the project's primary reference point.
Register the other paper as a reference source, but do not assume that
its method, claims, or code should be applied to the baseline.

Create only the minimum core project state. Do not analyze, compare,
implement, or run experiments yet.
```
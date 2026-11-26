# Notes from the build

I am keeping these because they are the bits a README tends to hide.

First version of the check used a train/test split from scikit-learn. I standardised the features so distance would mean the same thing for every column. Then I asked for the nearest training neighbour of each test row. Close means suspicious.

The first push had a mistake. I copied a hidden folder twice, so the repo had `.github/.github`. I removed it and pushed again. I also removed a build folder called `splitguard.egg-info` that pip had created on my machine.

Then I ran the tool on my ASL data. It said 416 of 2155 test rows had a near copy in train. I was not expecting that from raw data.

After that I tried a small CSV I made in a hurry. It crashed on a BOM in the header. I fixed the loader and added a test for it. That is why there is a test about a BOM.

The default threshold is 0.05. It is not magic. On a two column toy file it called two clean rows a leak. At 0.01 it behaved. If your data looks nothing like hand landmarks, try a few values before you trust the verdict.

I did not put this on a package index. Maybe later, if someone asks.

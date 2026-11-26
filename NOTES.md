# Notes from the build

I am keeping these because they are the bits a README tends to hide.

First version of the check used a train/test split from scikit-learn. I standardised the features so distance would mean the same thing for every column. Then I asked for the nearest training neighbour of each test row. Close means suspicious.

The first push had a mistake. I copied a hidden folder twice, so the repo had `.github/.github`. I removed it and pushed again. I also removed a build folder called `splitguard.egg-info` that pip had created on my machine.

Then I ran the tool on my ASL data. It said 416 of 2155 test rows had a near copy in train. I was not expecting that from raw data.

After that I tried a small CSV I made in a hurry. It crashed on a BOM in the header. I fixed the loader and added a test for it. That is why there is a test about a BOM.

I picked 0.05 because it worked on landmark features. That was a guess. A two column toy file called two clean rows a leak at that value. At 0.01 it behaved. Try a few values on your own data before you trust any verdict.

Later I added `--explain`, because a verdict without a reason is not very useful. It prints the test row, the train row it matched and the distance. `--json` came next so a script can read the report.

I also added a gate on pickle files. Python pickle can run code when it opens a file. It felt wrong to ship a tool that opens any pickle you point at it without asking. Now you need `--allow-pickle`. CSV needs no such flag.

I made an example CSV with 20 known duplicate pairs so someone can try the tool without using their own data. It found 7 of them at the default threshold. That is not all 20, because only a fraction of duplicates land in the test half after the split.

The benchmark is small and honest. On my machine, 10k rows and 8 features took about 0.133 seconds. Do not treat that as a promise for your data.

I did not put this on a package index. Maybe later, if someone asks.

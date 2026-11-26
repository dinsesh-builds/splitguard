# How this started

I was training a model to read ASL fingerspelling from webcam frames. The dataset had 36 signs. Each sign had many photos from the same camera sessions.

To make more training data, I added small random noise to the landmark features. That is a normal trick. It makes the model see slightly different versions of each sample.

Then I split into train and test.

The order was wrong. Adding noise first meant a near copy of a test image could be in the training set. The score looked good for the wrong reason.

## The fix

Split the data first. Then augment only the training part. That part was done in the ASL repo.

Then I wanted to know if the raw data was already a problem, before any augmentation.

## The check

I ran SplitGuard on the raw `data.pickle`. The exact command was:

```
python -m splitguard.cli data.pickle --allow-pickle
```

The output:

```
Train / test: 8619 / 2155
Near duplicates in test: 416 (19.3%)
Threshold: 0.05
Verdict: LEAK
```

So about one in five test rows had a near copy in the training set. The photos came from short bursts on the same camera. That is where the copies came from. Augmentation was not involved in this number.

## What I changed after that

- Moved augmentation after the split in the ASL training script.
- Added balanced class weights to the parameter search.
- Linked this tool from the ASL README so the number is not buried.
- Wrote down the limitation instead of hiding it.

## What the number means

One threshold on one feature format gives one number. Change the threshold and the number moves. I would not quote 19.3 percent without saying how I got it.

The model can still be useful. The score just needs context before anyone repeats it.

The ASL repo is here: https://github.com/dinsesh-builds/asl-sign-language

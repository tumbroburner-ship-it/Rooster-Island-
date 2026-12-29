# Audio

Generated click-track copies, placeholder tones, and voice takes stay
out of git. Recreate them with:

    python3 pipeline/tools/make_sample_media.py pipeline-sample-not-canon
    python3 pipeline/ri.py voice pipeline-sample-not-canon --placeholder

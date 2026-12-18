FROM ann-benchmarks

COPY ann_benchmarks/algorithms/zvec/zvec-0.9.0-cp310-cp310-manylinux_2_28_x86_64.whl /tmp/wheels/
RUN pip install /tmp/wheels/zvec-0.9.0-cp310-cp310-manylinux_2_28_x86_64.whl
RUN python -c "import zvec; print(zvec.__version__)"

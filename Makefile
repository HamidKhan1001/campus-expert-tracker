.PHONY: test demo doctor clean

test:
	python3 -m unittest discover -s tests

demo:
	python3 tracker.py --demo

doctor:
	python3 tracker.py --doctor

clean:
	rm -rf build dist src/*.egg-info __pycache__ */__pycache__ */*/__pycache__

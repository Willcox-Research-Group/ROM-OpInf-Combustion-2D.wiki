.PHONY: all clean

SHELL := zsh

%: $(wildcard %*.png)
	zsh movie.sh $*

all: temperature pressure methane xvelocity yvelocity specificvolume

clean:
	@rm *.mp4
	@rm *.gif
	@rm *.avi


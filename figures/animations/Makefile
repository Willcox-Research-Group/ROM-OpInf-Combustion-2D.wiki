.PHONY: all clean sensitivity comparison other

SHELL := zsh

sensitivity:
	zsh movie.sh sensitivity pressure
	zsh movie.sh sensitivity temperature
	zsh movie.sh sensitivity xvelocity
	zsh movie.sh sensitivity yvelocity
	# zsh movie.sh sensitivity specificvolume
	zsh movie.sh sensitivity methane
	zsh movie.sh sensitivity oxygen
	zsh movie.sh sensitivity water
	zsh movie.sh sensitivity carbondioxide

comparison:
	zsh movie.sh comparison pressure
	zsh movie.sh comparison temperature
	zsh movie.sh comparison xvelocity
	zsh movie.sh comparison yvelocity
	# zsh movie.sh comparison specificvolume
	zsh movie.sh comparison methane
	zsh movie.sh comparison oxygen
	zsh movie.sh comparison water
	zsh movie.sh comparison carbondioxide

other:
	zsh movie.sh other readme
	zsh movie.sh other species

all: sensitivity comparison other

clean:
	find . -type f -name "*.mp4" | xargs rm -fv
	find . -type f -name "*.gif" | xargs rm -fv
	find . -type f -name "*.avi" | xargs rm -fv
	find . -type f -name "palette.png" | xargs rm -fv

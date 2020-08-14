.PHONY: all clean

%.svg: %.pdf
	pdfcrop $< $<
	pdf2svg $< $@

all: bound_k10000_r047.svg comparepoddeim_CH4.svg comparepoddeim_CO2.svg comparepoddeim_H2O.svg comparepoddeim_O2.svg comparepoddeim_T.svg comparepoddeim_means.svg comparepoddeim_p.svg comparepoddeim_sums.svg comparepoddeim_vx.svg comparepoddeim_vy.svg comparepoddeim_xi.svg domain.svg poddeim_grid.svg pointtrace_CH4.svg pointtrace_CO2.svg pointtrace_H2O.svg pointtrace_O2.svg pointtrace_T.svg pointtrace_means.svg pointtrace_p.svg pointtrace_sums.svg pointtrace_vx.svg pointtrace_vy.svg pointtrace_xi.svg statistics_grid.svg svdvals_cumulative_energy.svg svdvals_decay.svg trace_grid.svg

clean:
	latexmk -c
	rm *.pdf


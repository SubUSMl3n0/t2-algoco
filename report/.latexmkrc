$out_dir = 'build';
$aux_dir = 'build';
$pdf_mode = 1;
$bibtex_use = 2;

$pdflatex = 'pdflatex -interaction=nonstopmode -synctex=1 %O %S';

$clean_ext = 'bbl run xml bcf blg fdb_latexmk fls synctex.gz toc out aux log';

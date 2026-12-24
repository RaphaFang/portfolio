# Called by build_data.py: Rscript export.R SOURCE_FOLDER OUTPUT_FOLDER
# Runs the project's own functions and writes results per gene and per gene set. No patient values are written.
a <- commandArgs(trailingOnly = TRUE); src <- a[1]; out <- a[2]
for (f in c("GSEA_functions.R", "hotelling.R", "dsk805utils.R")) source(file.path(src, f))
expr <- readRDS(file.path(src, "gene_expressions.RDS"))
relapse <- readRDS(file.path(src, "group.RDS")) == "relapse"
sets <- readRDS(file.path(src, "HML.RDS"))
stopifnot(ncol(expr) == 286, sum(relapse) == 69)
save <- function(x, name) write.csv(x, file.path(out, name), row.names = FALSE)

# The ranked list: signal-to-noise ratio per gene, highest in the relapse group first
score <- rank_genes(expr, relapse)$diff
save(data.frame(rank = seq_along(score), gene = names(score), score = score), "gene.csv")
save(do.call(rbind, lapply(names(sets), function(n) data.frame(id = n, rank = which(names(score) %in% sets[[n]])))), "member.csv")

# Hotelling's T2 for every set, as in main.R
x <- suppressWarnings(apply(t(expr), 2, yj_transform))
t2 <- function(v, g = relapse) two_sample_test(x[g, v], x[!g, v])
save(do.call(rbind, lapply(names(sets), function(n) {
  v <- intersect(sets[[n]], rownames(expr)); r <- t2(v)
  data.frame(id = n, genes = length(v), t2 = r$T2, t2_p = r$pvalue)
})), "t2.csv")

# How large T2 is with 69 and 217 patients when the groups do not differ (average), and the 5% limit it must pass
nu <- 284; p <- 2:250
save(data.frame(genes = p, average = nu * p / (nu - p - 1), needed = nu * p / (nu - p + 1) * qf(.95, p, nu - p + 1)), "size.csv")

# Two checks that are not in the report. 500 random sets of 102 genes with the real groups,
# and the same with the group labels shuffled. How often is p at or below 0.05?
set.seed(1)
real <- replicate(500, t2(sample(ncol(x), 102))$pvalue)
shuffled <- replicate(500, t2(sample(ncol(x), 102), sample(relapse))$pvalue)
save(data.frame(check = c("random_sets", "shuffled_labels"), genes = 102, draws = 500, significant = c(mean(real <= .05), mean(shuffled <= .05))), "check.csv")

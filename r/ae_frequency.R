# Base R cross-check for tests/test_ae_frequency_r.py. Run at the checkout root:
# Rscript --vanilla r/ae_frequency.R [--fisher] < counts.txt
# One whitespace-separated row per treatment, columns in outcome order.
# The small invented fixtures permit expanding one pair of scores per subject.

emit <- function(result) {
  values <- unlist(result)
  cat(sprintf("%s\t%.17g\n", names(values), values), sep = "")
}

args <- commandArgs(trailingOnly = TRUE)
if (identical(args, "--fixture")) {
  # Only the invented left-joined records of test_ae_frequency.inputs().
  # Derive the three cohorts separately and flatten each metric in row order.
  cross <- function(arm, outcome) {
    tab <- table(arm, outcome)
    totals <- addmargins(tab)
    list(n = c(t(totals)), pct = c(t(100 * totals / sum(tab))),
         row_pct = c(t(100 * prop.table(tab, 1))), col_pct = c(t(100 * prop.table(tab, 2))))
  }
  records <- read.csv("stdin", na.strings = "")
  eligible <- records[records$OK == 1, ]
  subjects <- eligible[!duplicated(eligible$USUBJID), ]
  events <- eligible[!is.na(eligible$AESEQ), ]
  events$G <- factor(events$G, levels = c("L", "H"))
  events <- events[order(events$DAY), ]
  first <- events[!duplicated(events$USUBJID), ]
  emit(list(binary = cross(subjects$T, subjects$USUBJID %in% events$USUBJID),
            each = cross(events$T, events$G), first = cross(first$T, first$G)))
  quit(status = 0)
}

stopifnot(!length(args) || identical(args, "--fisher"))
counts <- unname(as.matrix(read.table("stdin", header = FALSE, colClasses = "integer")))
stopifnot(all(dim(counts) >= 2), all(counts >= 0),
          all(rowSums(counts) > 0), all(colSums(counts) > 0))

test <- function(value, df) {
  list(value = unname(value), df = unname(df),
       p = unname(stats::pchisq(value, df, lower.tail = FALSE)))
}

# Small expected counts are deliberate. Compare the asymptotic tests as
# requested even when the same table also calls for an exact test.
pearson <- suppressWarnings(stats::chisq.test(counts, correct = FALSE))
fit <- stats::loglin(counts, list(1, 2), print = FALSE)
n <- sum(counts)
rho <- stats::cor(rep(row(counts), counts), rep(col(counts), counts))
binary <- all(dim(counts) == 2)
x2 <- unname(pearson$statistic)
phi <- if (binary) rho else sqrt(x2 / n)
result <- list(
  pearson = test(x2, pearson$parameter),
  likelihood_ratio = test(fit$lrt, fit$df),
  mantel_haenszel = test((n - 1) * rho^2, 1),
  phi = phi,
  contingency_coefficient = sqrt(x2 / (x2 + n)),
  cramer_v = phi / sqrt(min(dim(counts)) - 1)
)
if (binary) {
  corrected <- suppressWarnings(stats::chisq.test(counts, correct = TRUE))
  result$continuity_adjusted <- test(corrected$statistic, corrected$parameter)
}

if (length(args)) {
  # Reuse the registry's 1e-7 relative tie allowance. For larger tables
  # stats::fisher.test alone uses a wider tolerance (test.fisher.exact, 8).
  source("r/specfirstr/R/methods.R")
  stopifnot(any(dim(counts) == 2))
  two <- if (nrow(counts) == 2) counts else t(counts)
  log_mass <- sum(lchoose(colSums(two), two[1, ])) - lchoose(n, sum(two[1, ]))
  result$fisher <- list(table_probability = exp(log_mass))
  if (binary) {
    result$fisher$cell11_n <- counts[1, 1]
    result$fisher$left_p <- stats::fisher.test(counts, alternative = "less")$p.value
    result$fisher$right_p <- stats::fisher.test(counts, alternative = "greater")$p.value
    result$fisher$two_sided_p <- m_fisher_p(counts)
  } else {
    result$fisher$exact_p <- m_fisher_p(counts)
  }
}

emit(result)

# The R implementations of the method registry (PLAN.md section 7.3).
#
# One function per registry entry of standard/methods/, following its numbered
# semantics. The arithmetic comes from R's own stats package: quantile types 2
# and 7, chisq.test, fisher.test, and the F test of anova(lm()). The Python
# implementations in src/specfirst/machine/methods.py are written from the
# definitions, so that the two engines do not share an implementation (rule
# R11). Both are tested on the vectors in tests/methods/.
#
# A missing result is NA.

present <- function(values) {
  if (is.character(values)) values[!is.na(values) & values != ""] else values[!is.na(values)]
}

# count.subjects
m_count_subjects <- function(values) {
  length(unique(present(values)))
}

# count.records
m_count_records <- function(values) {
  length(present(values))
}

# percent.subjects
m_percent <- function(numerator, denominator) {
  if (is.na(numerator) || is.na(denominator) || denominator == 0) return(NA_real_)
  100 * numerator / denominator
}

# summary.continuous
QUANTILE_TYPES <- c(sas5 = 2L, r7 = 7L)

m_summary_continuous <- function(values, quantile_definition = "sas5",
                                 sd_denominator = "n_minus_1") {
  if (!quantile_definition %in% names(QUANTILE_TYPES)) {
    fail("unknown quantile definition '", quantile_definition, "'")
  }
  if (sd_denominator != "n_minus_1") fail("unknown sd denominator '", sd_denominator, "'")
  x <- as.numeric(present(values))
  n <- length(x)
  if (n == 0) {
    return(list(n = 0L, mean = NA_real_, sd = NA_real_, median = NA_real_, q1 = NA_real_,
                q3 = NA_real_, min = NA_real_, max = NA_real_))
  }
  q <- stats::quantile(x, c(0.25, 0.5, 0.75), type = QUANTILE_TYPES[[quantile_definition]],
                       names = FALSE)
  # Statement 10: equal values have no spread, whatever the rounding of the mean.
  spread <- if (n < 2) NA_real_ else if (min(x) == max(x)) 0 else stats::sd(x)
  list(n = n, mean = mean(x), sd = spread, median = q[2], q1 = q[1], q3 = q[3], min = min(x),
       max = max(x))
}

# A table of counts without the rows and columns whose total is 0.
reduced_table <- function(table) {
  if (length(table) == 0) return(matrix(0, 0, 0))
  if (any(is.na(table)) || any(table < 0) || any(table != round(table))) {
    fail("a table holds counts")
  }
  table[rowSums(table) > 0, colSums(table) > 0, drop = FALSE]
}

# test.cmh (statements of standard/methods/test.cmh.yaml)
#
#   strata: a list of count matrices, one per stratum, the same rows (the compared
#   groups) and columns (the values of the analysis variable, increasing)
#   values: those values, for table scores
#
# The algebra is written out here, as the statements give it: the base R
# mantelhaen.test gives the general association only.
m_cmh_p <- function(strata, values = NULL, statistic = "general_association",
                    scores = "table") {
  if (!statistic %in% c("general_association", "row_mean_scores")) {
    fail("test.cmh: unknown statistic '", statistic, "'")
  }
  if (!scores %in% c("table", "rank")) fail("test.cmh: unknown scores '", scores, "'")
  if (length(strata) == 0) return(NA_real_)
  shape <- dim(strata[[1]])
  for (table in strata) {
    if (!identical(dim(table), shape)) fail("test.cmh: the tables of the strata must have the same shape")
    if (any(is.na(table)) || any(table < 0) || any(table != round(table))) fail("test.cmh: a table holds counts")
  }
  if (statistic == "row_mean_scores" && scores == "table") {
    if (is.null(values) || length(values) != shape[2] || anyNA(values) || !all(is.finite(values))) {
      fail("test.cmh: table scores need one value per column, a number")
    }
  }
  total <- Reduce(`+`, strata)
  rows <- which(rowSums(total) > 0)
  columns <- which(colSums(total) > 0)
  r <- length(rows)
  k <- length(columns)
  if (r < 2 || k < 2) return(NA_real_)
  picked <- cbind(diag(r - 1), 0)
  g_sum <- NULL
  w_sum <- NULL
  for (table in strata) {
    x <- table[rows, columns, drop = FALSE]
    n <- sum(x)
    if (n < 2) next
    p <- rowSums(x) / n
    q <- colSums(x) / n
    mean <- n * kronecker(p, q)
    cov <- n * n / (n - 1) * kronecker(diag(p, r) - outer(p, p), diag(q, k) - outer(q, q))
    if (statistic == "general_association") {
      b <- kronecker(picked, cbind(diag(k - 1), 0))
    } else {
      if (scores == "table") {
        a <- as.numeric(values[columns])
      } else {
        totals <- colSums(x)
        a <- cumsum(totals) - totals + (totals + 1) / 2
      }
      b <- kronecker(picked, matrix(a, nrow = 1))
    }
    g <- b %*% (as.numeric(t(x)) - mean)  # the counts row by row (statement 3)
    w <- b %*% cov %*% t(b)
    g_sum <- if (is.null(g_sum)) g else g_sum + g
    w_sum <- if (is.null(w_sum)) w else w_sum + w
  }
  if (is.null(g_sum)) return(NA_real_)
  # Statement 4: the rank and the Moore-Penrose inverse with one tolerance.
  s <- svd(w_sum)
  tolerance <- max(s$d) * max(dim(w_sum)) * 2^-52
  kept <- s$d > tolerance
  df <- sum(kept)
  if (df == 0) return(NA_real_)
  inverse <- s$v[, kept, drop = FALSE] %*% (t(s$u[, kept, drop = FALSE]) / s$d[kept])
  statistic_value <- as.numeric(t(g_sum) %*% inverse %*% g_sum)
  stats::pchisq(statistic_value, df, lower.tail = FALSE)
}

# test.chisq
m_chisq_p <- function(table) {
  t <- reduced_table(table)
  if (nrow(t) < 2 || ncol(t) < 2) return(NA_real_)
  suppressWarnings(stats::chisq.test(t, correct = FALSE))$p.value
}

# test.fisher.exact
#
# A 2 x 2 table goes to stats::fisher.test, which sums the probabilities that
# are not larger than the observed one by more than a relative 1e-7: the
# allowance of statement 5.
#
# A larger table is summed here. fisher.test (the network algorithm FEXACT)
# allows a wider excess for it, so it counts a table that statement 5 leaves
# out (statement 8; review of real-2, finding F3). The sum is over every table
# with the observed margins, and more than FISHER_MAX_TABLES tables are
# refused (statement 6).
FISHER_RELATIVE_EXCESS <- 1e-7
FISHER_MAX_TABLES <- 1e7

m_fisher_p <- function(table, max_tables = FISHER_MAX_TABLES) {
  t <- reduced_table(table)
  if (nrow(t) < 2 || ncol(t) < 2) return(NA_real_)
  if (nrow(t) == 2 && ncol(t) == 2) return(min(1, stats::fisher.test(t)$p.value))
  min(1, fisher_sum(t, max_tables))
}

# The sum of statement 4. The tables are walked row by row and cell by cell.
# The last cell of a row and the whole last row are what is left; the largest
# row and the largest column are put last, so that the cells that are walked
# are bounded by the smaller totals. The last free cell of the walk is taken
# for all its values at once.
fisher_sum <- function(t, max_tables) {
  t <- t[order(rowSums(t)), order(colSums(t)), drop = FALSE]
  row_totals <- rowSums(t)
  nr <- nrow(t)
  nc <- ncol(t)
  total <- sum(t)
  log_factorial <- c(0, cumsum(log(seq_len(total))))  # element k + 1 is log(k!)
  constant <- sum(log_factorial[row_totals + 1]) + sum(log_factorial[colSums(t) + 1]) -
    log_factorial[total + 1]
  limit <- constant - sum(log_factorial[t + 1]) + log1p(FISHER_RELATIVE_EXCESS)
  state <- new.env()
  state$sum <- 0
  state$tables <- 0
  # i, j: the cell to fill. left: what every column still has to take.
  # cells: the sum of log(count!) over the cells filled so far.
  walk <- function(i, j, left_in_row, left, cells) {
    # What the later columns can still take bounds this cell from below.
    lowest <- max(0, left_in_row - sum(left[(j + 1):nc]))
    highest <- min(left_in_row, left[j])
    if (lowest > highest) return(invisible(NULL))
    counts <- lowest:highest
    if (i == nr - 1 && j == nc - 1) {
      rest <- left_in_row - counts  # the last cell of this row
      last_row <- log_factorial[left[j] - counts + 1] + log_factorial[left[nc] - rest + 1]
      if (nc > 2) last_row <- last_row + sum(log_factorial[left[seq_len(nc - 2)] + 1])
      log_probability <- constant - cells - log_factorial[counts + 1] -
        log_factorial[rest + 1] - last_row
      state$tables <- state$tables + length(counts)
      if (state$tables > max_tables) {
        fail("test.fisher.exact: more than ", format(max_tables, scientific = FALSE),
             " tables to sum; the method does not approximate")
      }
      state$sum <- state$sum + sum(exp(log_probability[log_probability <= limit]))
      return(invisible(NULL))
    }
    for (count in counts) {
      after <- left
      after[j] <- left[j] - count
      if (j == nc - 1) {  # the last cell of a row is what the row has left
        rest <- left_in_row - count
        after[nc] <- left[nc] - rest
        walk(i + 1, 1, row_totals[i + 1], after,
             cells + log_factorial[count + 1] + log_factorial[rest + 1])
      } else {
        walk(i, j + 1, left_in_row - count, after, cells + log_factorial[count + 1])
      }
    }
    invisible(NULL)
  }
  walk(1, 1, row_totals[1], colSums(t), 0)
  state$sum
}

# test.anova.oneway
m_anova_oneway_p <- function(groups) {
  groups <- lapply(groups, function(g) as.numeric(present(g)))
  groups <- groups[lengths(groups) > 0]
  k <- length(groups)
  n <- sum(lengths(groups))
  if (k < 2 || n - k < 1) return(NA_real_)
  if (all(vapply(groups, function(g) min(g) == max(g), TRUE))) {  # statement 5: SSW is 0
    firsts <- vapply(groups, function(g) g[1], 0)
    return(if (length(unique(firsts)) > 1) 0 else NA_real_)
  }
  y <- unlist(groups)
  g <- factor(rep(seq_len(k), lengths(groups)))
  stats::anova(stats::lm(y ~ g))[["Pr(>F)"]][1]
}

# ---- estimate.km_product_limit, test.logrank (issue #32, ADR-045) ------------------------
#
# Written from the statements in base R, not with the survival package: the
# recomputation scripts of issue #29 take survival::survfit and survdiff, and
# the two must not share an implementation, and no code of survival is copied or
# translated here (it is LGPL; ADR-045). The median follows statement 7, which
# states in our own words the documented rule of survival::quantile.survfit.

KM_TRANSFORMS <- c("log_log", "log", "linear")
HALF_TOLERANCE <- 2^-26  # statement 7: sqrt(.Machine$double.eps)

# Statement 1: the records with a time and a censor value; list(time, event).
time_records <- function(time, censor, where = "time-to-event") {
  if (length(time) != length(censor)) fail(where, ": the times and censor values differ in length")
  if (is.character(time) || is.character(censor)) {
    fail(where, ": a time and a censor value are numbers")
  }
  keep <- !is.na(time) & !is.na(censor)
  time <- as.numeric(time[keep])
  censor <- as.numeric(censor[keep])
  if (any(!is.finite(time)) || any(!is.finite(censor))) {
    fail(where, ": a time or censor value is not finite")
  }
  if (any(time < 0)) fail(where, ": a negative time")
  list(time = time, event = censor == 0)
}

# Statements 2, 3 and 5: one row per distinct time, with n, d, c, S and V (NaN where S is 0).
km_table <- function(time, censor) {
  r <- time_records(time, censor, "estimate.km_product_limit")
  times <- sort(unique(r$time))
  n_all <- length(r$time)
  none <- numeric(length(times))  # a cell without records gives no row (statement 9)
  rows <- data.frame(time = times, n = none, d = none, c = none, s = none + 1, v = none)
  n <- n_all
  s <- 1
  v <- 0
  for (i in seq_along(times)) {
    at <- r$time == times[i]
    d <- sum(at & r$event)
    c <- sum(at & !r$event)
    if (d > 0) {
      s <- s * ((n - d) / n)
      v <- if (is.nan(v) || n == d) NaN else v + d / (n * (n - d))
    }
    rows$n[i] <- n
    rows$d[i] <- d
    rows$c[i] <- c
    rows$s[i] <- s
    rows$v[i] <- v
    n <- n - d - c
  }
  rows
}

# Statement 4: the data of the curve, one row per time and mark, the censored row of a
# time first (the Python engine writes the event row first; statement 4 says the order
# within a time is not a semantic option).
km_curve <- function(time, censor) {
  table <- km_table(time, censor)
  out <- list()
  for (i in seq_len(nrow(table))) {
    if (table$c[i] > 0) {
      out[[length(out) + 1]] <- list(time = table$time[i], mark = "censored",
                                     count = table$c[i], s = table$s[i], n = table$n[i])
    }
    if (table$d[i] > 0) {
      out[[length(out) + 1]] <- list(time = table$time[i], mark = "event",
                                     count = table$d[i], s = table$s[i], n = table$n[i])
    }
  }
  out
}

# Statement 6: the pointwise limits, NaN where missing.
km_limits <- function(s, v, transform, z) {
  if (is.nan(v) || s == 0) return(c(NaN, NaN))
  root <- sqrt(v)
  if (transform == "linear") {
    low <- s - z * s * root
    high <- s + z * s * root
  } else if (transform == "log") {
    low <- s * exp(-z * root)
    high <- s * exp(z * root)
  } else if (transform == "log_log") {
    if (s == 1) return(c(NaN, NaN))
    log_s <- log(s)
    g <- log(-log_s)
    h <- z * root / abs(log_s)
    low <- exp(-exp(g + h))
    high <- exp(-exp(g - h))
  } else {
    fail("estimate.km_product_limit: unknown ci_transform '", transform, "'")
  }
  c(min(max(low, 0), 1), min(max(high, 0), 1))
}

# Statement 7: where the step curve C comes down to 1/2; `curve` holds C at every time
# of the records, in increasing order of `times`, NaN where it is missing.
km_median <- function(times, curve) {
  if (length(times) == 0) return(NA_real_)
  at <- c(0, times)
  value <- c(1, curve)
  value[is.na(value)] <- NaN  # the missing values are one value
  if (!any(!is.na(value) & value <= 0.5)) return(NA_real_)
  # Only the first point of each value of C stays.
  kept <- match(value, value) == seq_along(value)
  at <- at[kept]
  value <- value[kept]
  time_of_largest <- function(level) {
    under <- which(!is.na(value) & value <= level)
    if (length(under) == 0) return(NA_real_)
    at[under[which.max(value[under])]]
  }
  a <- time_of_largest(0.5 + HALF_TOLERANCE)
  b <- time_of_largest(0.5 - HALF_TOLERANCE)
  end <- value[length(value)]
  if (!is.na(a) && !is.na(end) && abs(end - 0.5) < HALF_TOLERANCE) {
    return((a + times[length(times)]) / 2)  # C ends at 1/2: the midpoint of that last part
  }
  if (is.na(a) || is.na(b)) return(NA_real_)
  (a + b) / 2
}

m_km_summary <- function(time, censor, ci_transform = "log_log", confidence_level = 95) {
  if (!ci_transform %in% KM_TRANSFORMS) {
    fail("estimate.km_product_limit: unknown ci_transform '", ci_transform, "'")
  }
  table <- km_table(time, censor)
  out <- list(n_events = sum(table$d), n_censored = sum(table$c), median = NA_real_,
              median_lower_cl = NA_real_, median_upper_cl = NA_real_)
  if (nrow(table) == 0) return(out)
  z <- stats::qnorm((1 + as.numeric(confidence_level) / 100) / 2)
  limits <- mapply(function(s, v) km_limits(s, v, ci_transform, z), table$s, table$v)
  out$median <- km_median(table$time, table$s)
  out$median_lower_cl <- km_median(table$time, limits[1, ])
  out$median_upper_cl <- km_median(table$time, limits[2, ])
  out
}

# test.logrank. group: the index of a record's group (NA for none) among `groups`
# groups; strata: a stratum key per record (NA where a stratum column is missing), or
# NULL for one stratum.
m_logrank_p <- function(time, censor, group, groups, strata = NULL) {
  if (is.null(strata)) strata <- rep("", length(time))
  if (length(unique(c(length(time), length(censor), length(group), length(strata)))) != 1) {
    fail("test.logrank: the records' columns differ in length")
  }
  if (is.character(time) || is.character(censor)) fail("test.logrank: a time and a censor value are numbers")
  keep <- !is.na(time) & !is.na(censor) & !is.na(group) & !is.na(strata)
  r0 <- time_records(time[keep], censor[keep], "test.logrank")
  member <- as.integer(group[keep])
  key <- strata[keep]
  present <- sort(unique(member))
  if (length(present) < 2 || !any(r0$event)) return(NA_real_)
  position <- match(member, present)
  r <- length(present)
  u <- numeric(r)
  v <- matrix(0, r, r)
  for (stratum in sort(unique(key), method = "radix")) {
    here <- key == stratum
    times <- r0$time[here]
    events <- r0$event[here]
    g <- position[here]
    for (t in sort(unique(times[events]))) {
      at_risk <- times >= t
      died <- times == t & events
      n <- sum(at_risk)
      d <- sum(died)
      n_g <- vapply(seq_len(r), function(i) sum(at_risk & g == i), 0)
      d_g <- vapply(seq_len(r), function(i) sum(died & g == i), 0)
      u <- u + d_g - d * n_g / n
      if (n > 1) {
        w <- d * (n - d) / (n - 1)
        share <- n_g / n
        v <- v + w * (diag(share, r) - outer(share, share))
      }
    }
  }
  s <- svd(v)
  tolerance <- max(s$d) * max(dim(v)) * 2^-52
  kept <- s$d > tolerance
  df <- sum(kept)
  if (df == 0) return(NA_real_)
  inverse <- s$v[, kept, drop = FALSE] %*% (t(s$u[, kept, drop = FALSE]) / s$d[kept])
  statistic_value <- as.numeric(t(u) %*% inverse %*% u)
  stats::pchisq(statistic_value, df, lower.tail = FALSE)
}

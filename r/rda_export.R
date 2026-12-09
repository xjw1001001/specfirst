#!/usr/bin/env Rscript
# One R data file (.rda) as JSON, for the reproduction kits (real-6, ADR-042).
#
#   Rscript --vanilla r/rda_export.R <in.rda> <out.json>
#
# Base R's load() reads the file into an environment of its own; jsonlite, from
# the locked library alone (lesson 6), writes every data frame it holds:
#
#   {"file": ..., "objects": [{"name", "class", "label", "rows",
#     "columns": [{"name", "type", "label", "tz", "levels", "values"}]}]}
#
# type      character, integer, logical, double, Date, POSIXct or factor; any
#           other class of a column stops the export with its name
# values    one per row, null for NA. A double, a Date (days since 1970-01-01)
#           and a POSIXct (seconds since 1970-01-01 UTC) are written as the
#           hexadecimal text of the double (C99 "%a"), so that nothing is lost
#           on the way; NaN, Inf and -Inf as those words. A factor gives the
#           text of its level.
# label     the attribute "label" of the column or of the data frame, or null
#
# The output depends on the file alone: no clock, no locale (LC_ALL is C).

lib <- Sys.getenv("SPECFIRST_R_LIBS")
if (!nzchar(lib)) stop("SPECFIRST_R_LIBS is not set; run `. scripts/env.sh` first", call. = FALSE)
.libPaths(lib, include.site = FALSE)
invisible(Sys.setlocale("LC_COLLATE", "C"))
options(warn = 2)

args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 2) stop("usage: rda_export.R <in.rda> <out.json>", call. = FALSE)

text_or_null <- function(value) {
  if (is.null(value) || length(value) != 1 || is.na(value)) return(NULL)
  enc2utf8(as.character(value))
}

hex <- function(x) {
  out <- sprintf("%a", as.double(x))
  out[is.nan(x)] <- "NaN"
  out[is.infinite(x) & x > 0] <- "Inf"
  out[is.infinite(x) & x < 0] <- "-Inf"
  out[is.na(x) & !is.nan(x)] <- NA_character_
  out
}

column_of <- function(name, x) {
  label <- text_or_null(attr(x, "label", exact = TRUE))
  tz <- NULL
  levels <- NULL
  if (inherits(x, "POSIXct")) {
    type <- "POSIXct"
    tz <- attr(x, "tzone", exact = TRUE)
    tz <- if (is.null(tz) || !nzchar(tz[1])) "" else tz[1]
    values <- hex(unclass(x))
  } else if (inherits(x, "Date")) {
    type <- "Date"
    values <- hex(unclass(x))
  } else if (is.factor(x)) {
    type <- "factor"
    levels <- I(enc2utf8(levels(x)))
    values <- enc2utf8(as.character(x))
  } else if (is.character(x)) {
    type <- "character"
    values <- enc2utf8(x)
  } else if (is.logical(x)) {
    type <- "logical"
    values <- as.vector(x)
  } else if (is.integer(x) && is.null(attr(x, "class", exact = TRUE))) {
    type <- "integer"
    values <- as.vector(x)
  } else if (is.double(x) && is.null(attr(x, "class", exact = TRUE))) {
    type <- "double"
    values <- hex(as.vector(x))
  } else {
    stop(sprintf("column %s: class %s is not exported", name,
                 paste(class(x), collapse = "/")), call. = FALSE)
  }
  list(name = name, type = type, label = label, tz = tz, levels = levels, values = I(values))
}

where <- new.env(parent = emptyenv())
found <- sort(load(args[1], envir = where))
objects <- list()
for (name in found) {
  value <- get(name, envir = where, inherits = FALSE)
  if (!is.data.frame(value)) next
  columns <- lapply(names(value), function(column) column_of(column, value[[column]]))
  objects[[length(objects) + 1]] <- list(
    name = name, class = I(class(value)),
    label = text_or_null(attr(value, "label", exact = TRUE)),
    rows = nrow(value), columns = columns)
}
if (length(objects) == 0) stop(sprintf("%s holds no data frame", args[1]), call. = FALSE)
text <- jsonlite::toJSON(list(file = basename(args[1]), objects = objects),
                         auto_unbox = TRUE, null = "null", na = "null", digits = NA)
con <- file(args[2], open = "wb")
writeLines(enc2utf8(as.character(text)), con, useBytes = TRUE)
close(con)

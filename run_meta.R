#!/usr/bin/env Rscript
# Independent metafor implementation, used to validate run_meta.py.
# Random-effects (REML) on Fisher's z with Knapp-Hartung, tau^2, Q, I^2 and
# 95% prediction intervals; plus the measurement-modality moderator test.

suppressPackageStartupMessages({
  library(metafor)
})

here <- dirname(normalizePath(sub("--file=", "",
        grep("--file=", commandArgs(trailingOnly = FALSE), value = TRUE)[1])))
if (is.na(here) || !nzchar(here)) here <- "."
d <- read.csv(file.path(here, "coding_sheet.csv"), stringsAsFactors = FALSE)

out <- list()
rels <- names(sort(table(d$relationship), decreasing = TRUE))

cat(sprintf("%-34s %2s %6s %7s %18s %8s %6s %18s\n",
            "relationship", "k", "N", "r", "95% CI", "tau2", "I2", "95% PI"))
cat(strrep("-", 108), "\n")

for (rel in rels) {
  s <- d[d$relationship == rel, ]
  if (nrow(s) < 2) next
  fit <- try(rma(yi = s$fisher_z, vi = s$se_z^2, method = "REML", test = "knha"), silent = TRUE)
  if (inherits(fit, "try-error")) next
  # Prediction interval on t with k-2 df, following Higgins, Thompson and
  # Spiegelhalter (2009) and IntHout et al. (2016), which is what the manuscript
  # cites. metafor's predict() default uses the model's residual df (k-1 here),
  # giving a narrower interval; k-2 is the more conservative convention and the
  # one the cited sources define.
  pil <- NA; pih <- NA
  if (fit$k > 2) {
    pise <- sqrt(fit$tau2 + fit$se^2)
    pcrit <- qt(0.975, df = fit$k - 2)
    pil <- tanh(fit$b[1] - pcrit * pise)
    pih <- tanh(fit$b[1] + pcrit * pise)
  }
  out[[rel]] <- list(k = fit$k, n_total = sum(s$n), r = tanh(fit$b[1]),
                     ci_low = tanh(fit$ci.lb), ci_high = tanh(fit$ci.ub),
                     tau2 = fit$tau2, Q = fit$QE, p_Q = fit$QEp, I2 = fit$I2,
                     pi_low = pil, pi_high = pih, p_value = fit$pval)
  cat(sprintf("%-34s %2d %6d %+7.3f [%+.3f,%+.3f] %8.4f %5.1f%% [%+.2f,%+.2f]\n",
              rel, fit$k, sum(s$n), tanh(fit$b[1]), tanh(fit$ci.lb), tanh(fit$ci.ub),
              fit$tau2, fit$I2, pil, pih))
}
cat(strrep("-", 108), "\n")

# modality moderator, pooled across relationships that have both modalities
both <- names(which(sapply(split(d$measurement_modality, d$relationship),
                           function(x) length(unique(x)) > 1)))
sub <- d[d$relationship %in% both, ]
if (nrow(sub) > 3) {
  mod <- try(rma(yi = sub$fisher_z, vi = sub$se_z^2,
                 mods = ~ measurement_modality, method = "REML", test = "knha"), silent = TRUE)
  if (!inherits(mod, "try-error")) {
    cat("\nModality moderator (all relationships with both modalities pooled):\n")
    print(summary(mod))
    out[["_modality_moderator"]] <- list(
      QM = mod$QM, QMp = mod$QMp,
      estimate = as.numeric(mod$b), se = as.numeric(mod$se), pval = as.numeric(mod$pval))
  }
}

jsonlite::write_json(out, file.path(here, "out", "results_R.json"),
                     auto_unbox = TRUE, digits = 6)
cat("\n-> out/results_R.json\n")

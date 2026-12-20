#pragma once

#include <cstddef>

namespace {{PKG}} {

/// Online mean and sample variance (Welford's algorithm). Example class: replace with real code.
class RunningStats {
 public:
  static constexpr std::size_t MIN_VARIANCE_SAMPLES = 2;

  void addSample(double value);
  void reset();

  [[nodiscard]] std::size_t sampleCount() const;
  /// Throws std::logic_error when no samples were added.
  [[nodiscard]] double mean() const;
  /// Sample variance. Throws std::logic_error with fewer than MIN_VARIANCE_SAMPLES samples.
  [[nodiscard]] double variance() const;

 private:
  std::size_t sample_count = 0;
  double running_mean = 0.0;
  double sum_squared_diff = 0.0;
};

}  // namespace {{PKG}}

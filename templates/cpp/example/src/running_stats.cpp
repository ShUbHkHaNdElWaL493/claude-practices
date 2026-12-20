#include "{{PKG}}/running_stats.hpp"

#include <stdexcept>

namespace {{PKG}} {

void RunningStats::addSample(double value) {
  ++sample_count;
  const double delta = value - running_mean;
  running_mean += delta / static_cast<double>(sample_count);
  sum_squared_diff += delta * (value - running_mean);
}

void RunningStats::reset() {
  sample_count = 0;
  running_mean = 0.0;
  sum_squared_diff = 0.0;
}

std::size_t RunningStats::sampleCount() const { return sample_count; }

double RunningStats::mean() const {
  if (sample_count == 0) {
    throw std::logic_error("mean() needs at least one sample");
  }
  return running_mean;
}

double RunningStats::variance() const {
  if (sample_count < MIN_VARIANCE_SAMPLES) {
    throw std::logic_error("variance() needs at least two samples");
  }
  return sum_squared_diff / static_cast<double>(sample_count - 1);
}

}  // namespace {{PKG}}

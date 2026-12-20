#include <cstdlib>
#include <iostream>
#include <string>

#include "{{PKG}}/running_stats.hpp"

// Usage: {{PKG}}_app 1.5 2 3.25 ...   -> prints count, mean and variance of the arguments.
int main(int argc, char** argv) {
  {{PKG}}::RunningStats running_stats;
  for (int arg_index = 1; arg_index < argc; ++arg_index) {
    running_stats.addSample(std::stod(argv[arg_index]));
  }
  std::cout << "count: " << running_stats.sampleCount() << '\n';
  if (running_stats.sampleCount() > 0) {
    std::cout << "mean: " << running_stats.mean() << '\n';
  }
  if (running_stats.sampleCount() >= {{PKG}}::RunningStats::MIN_VARIANCE_SAMPLES) {
    std::cout << "variance: " << running_stats.variance() << '\n';
  }
  return EXIT_SUCCESS;
}

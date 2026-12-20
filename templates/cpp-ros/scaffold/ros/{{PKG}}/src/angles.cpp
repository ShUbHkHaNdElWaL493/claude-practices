#include "{{PKG}}/angles.hpp"

#include <cmath>

namespace {{PKG}} {

double wrap_angle(double radians) {
  const double two_pi = 2.0 * M_PI;
  double wrapped = std::fmod(radians + M_PI, two_pi);
  if (wrapped < 0.0) {
    wrapped += two_pi;
  }
  return wrapped - M_PI;
}

double angle_diff(double from, double to) { return wrap_angle(to - from); }

}  // namespace {{PKG}}

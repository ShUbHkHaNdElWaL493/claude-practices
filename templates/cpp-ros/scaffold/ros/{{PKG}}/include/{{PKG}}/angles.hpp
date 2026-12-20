#pragma once

namespace {{PKG}} {

/// Wrap an angle in radians to the half-open interval [-pi, pi).
double wrap_angle(double radians);

/// Signed shortest angular distance from `from` to `to`, in [-pi, pi).
double angle_diff(double from, double to);

}  // namespace {{PKG}}

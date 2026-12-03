export function review(current, submitted) {
  return current.revision === submitted.revision && current.pence === submitted.pence
    ? "Ready to book" : "Hold for office review";
}

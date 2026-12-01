// Error message extraction from API responses
export function getErrorMessage(error) {
  const detail =
    error?.response?.data?.detail ?? error?.data?.detail ?? error?.detail;

  if (typeof detail === "string") {
    return detail;
  }

  if (Array.isArray(detail)) {
    return detail
      .map((err) => {
        if (typeof err === "string") return err;
        return err?.msg ?? "Invalid input";
      })
      .join(". ");
  }

  return "An error occurred. Please try again.";
}

// show bootstrap toast by ID
export function showToast(toastId) {
  const toast = bootstrap.Toast.getOrCreateInstance(
    document.getElementById(toastId),
  );
  toast.show();
  return toast;
}

// hide bootstrap toast ID
export function hideToast(toastId) {
  const toast = bootstrap.Toast.getInstance(document.getElementById(toastId));
  if (toast) toast.hide();
}

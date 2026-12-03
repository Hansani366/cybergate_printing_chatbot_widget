// English text for the error codes of the API ({"detail": "<code>"}).

const TEXT: Record<string, string> = {
  network_error: "We cannot reach the server. Check your internet connection and try again.",
  chat_not_found: "This chat has ended. A new chat will start.",
  too_many_messages: "You are sending messages too fast. Wait a minute and try again.",
  too_many_requests: "Too many tries. Wait a minute and try again.",
  chat_unavailable: "The chat is not available now. You can still order with the form.",
  llm_failed: "The chat is not available now. You can still order with the form.",
  empty_message: "Type a message first.",
  file_too_large: "The file is larger than 25 MB. Send a smaller file.",
  file_empty: "The file is empty.",
  file_type_not_allowed: "We accept PDF and DOCX and JPG and PNG files only.",
  file_type_mismatch: "The file name does not match the file type. Check the file and try again.",
  file_has_macros: "Files with macros are not accepted. Save it as a normal DOCX or PDF.",
  file_password_protected: "The PDF has a password. Remove the password and upload it again.",
  file_unreadable: "We cannot read this file. Save it again as a PDF and try again.",
  docx_page_count_unknown: "We cannot count the pages of this DOCX file. Save it as a PDF and upload it again.",
  too_many_files: "You have uploaded the most files for one chat.",
  summary_out_of_date: "A detail changed after this card was shown. Please check the newest card.",
  order_already_placed: "This order is already placed.",
  order_not_found: "No order matches this order number and phone number.",
  material_not_available: "This paper is not available now.",
  too_many_copies: "We take 1 to 1000 copies in one order.",
  invalid_order: "Some details need a fix. Check the fields marked in red.",
  wrong_login: "The email or password is wrong.",
  account_disabled: "This account is disabled. Ask the admin.",
  not_logged_in: "Please log in.",
  session_expired: "Your session has ended. Please log in again.",
  not_allowed: "Only the admin can do this.",
  material_exists: "A material with this name already exists.",
  email_exists: "An account with this email already exists.",
  cannot_change_own_account: "You cannot disable your own account or remove your own admin role.",
  invalid_size: "Sizes are A5 and A4 and A3.",
  link_expired: "This link has expired.",
};

export function errorText(code: string, status = 0): string {
  if (TEXT[code]) return TEXT[code];
  if (status === 422) return "Some details are not valid. Check them and try again.";
  if (status >= 500) return "Something went wrong on our side. Try again in a minute.";
  return "Something went wrong. Try again.";
}

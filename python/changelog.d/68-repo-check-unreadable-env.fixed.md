`dk repo check|apply`: an environment, Pages site or branch counts as missing only when GitHub
answers 404. Any other failed read is now an error with GitHub's answer, and a 403 names the
permission the token needs (`actions: read` for an environment).

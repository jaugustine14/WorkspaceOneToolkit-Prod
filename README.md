# WorkspaceOneToolkit - Defaults

> ⚠️ **Disclaimer:** I am not a developer — these are scripts I’ve built and used over the years as an administrator. Use them at your own risk. I am not responsible for any impact these scripts may have on your environment or its nuances. You take sole responsibility for testing and validating **in a non-production environment first**.

---

## General Notes

- All **usernames**, **passwords**, **API keys**, etc., are configured to use the **Prod** environment variables.
  - You can duplicate the variable file or add extra lines for UAT, then comment/uncomment the appropriate environment as needed.
- The **Workspace ONE server URL** is set to **prompt** by default.
  - This can be hard-coded to a variable (as noted in comments within the scripts) if preferred.
- Script exports will save to the `Exports` folder under the directory you run the repository from.
  - Files are grouped by environment name and date.
- Most scripts require you to run `GetAllDevices.py` *first* — this exports device data to a `.csv` that other scripts depend on.
- **Users will not delete if they are still enrolled on a device.**
  - Run device cleanup scripts *before* user cleanup scripts if attempting a comprehensive cleanup.

---

## Want Prompted Input Instead of Environment Variables?

Modify the following section in your scripts:

```python
InputURL = input("Server Number (If your Server is CN123 then input 123):\n")
api_url = 'https://as' + InputURL + '.awmdm.com/api'

InputUsername = input("Username:\n")
api_username = InputUsername

InputPassword = input("Password:\n")
api_password = InputPassword

InputAPIKey = input("API Key:\n")
api_key = InputAPIKey

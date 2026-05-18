const TOKEN_KEY = 'case_token'

export function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token)
}

export function removeToken() {
  localStorage.removeItem(TOKEN_KEY)
}

export function getUser() {
  const user = localStorage.getItem('case_user')
  return user ? JSON.parse(user) : null
}

export function setUser(user) {
  localStorage.setItem('case_user', JSON.stringify(user))
}

export function removeUser() {
  localStorage.removeItem('case_user')
}

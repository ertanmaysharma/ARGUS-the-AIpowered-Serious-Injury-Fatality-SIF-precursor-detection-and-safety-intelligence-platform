const API_BASE = '/api';

class ApiService {
  constructor() {
    this.token = localStorage.getItem('argus_token');
    this.refreshToken = localStorage.getItem('argus_refresh_token');
  }

  setTokens(accessToken, refreshToken) {
    this.token = accessToken;
    this.refreshToken = refreshToken;
    localStorage.setItem('argus_token', accessToken);
    if (refreshToken) localStorage.setItem('argus_refresh_token', refreshToken);
  }

  clearTokens() {
    this.token = null;
    this.refreshToken = null;
    localStorage.removeItem('argus_token');
    localStorage.removeItem('argus_refresh_token');
  }

  async request(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    const headers = { 'Content-Type': 'application/json', ...options.headers };
    if (this.token) headers['Authorization'] = `Bearer ${this.token}`;

    try {
      const res = await fetch(url, { ...options, headers });
      const data = await res.json();
      if (res.status === 401 && this.refreshToken) {
        const refreshed = await this.refresh();
        if (refreshed) {
          headers['Authorization'] = `Bearer ${this.token}`;
          const res2 = await fetch(url, { ...options, headers });
          return await res2.json();
        }
      }
      return data;
    } catch (error) {
      return { success: false, error: { code: 'NETWORK_ERROR', message: 'Connection failed' } };
    }
  }

  async refresh() {
    try {
      const res = await fetch(`${API_BASE}/auth/refresh`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${this.refreshToken}`,
        },
      });
      const data = await res.json();
      if (data.success) {
        this.token = data.data.access_token;
        localStorage.setItem('argus_token', this.token);
        return true;
      }
      this.clearTokens();
      return false;
    } catch {
      this.clearTokens();
      return false;
    }
  }

  // Auth
  login(email, password) {
    return this.request('/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) });
  }
  register(data) {
    return this.request('/auth/register', { method: 'POST', body: JSON.stringify(data) });
  }
  getMe() {
    return this.request('/auth/me');
  }
  logout() {
    return this.request('/auth/logout', { method: 'POST' });
  }

  // Incidents
  getIncidents(params = {}) {
    const q = new URLSearchParams(params).toString();
    return this.request(`/incidents?${q}`);
  }
  getIncident(id) {
    return this.request(`/incidents/${id}`);
  }
  createIncident(data) {
    return this.request('/incidents', { method: 'POST', body: JSON.stringify(data) });
  }
  updateIncident(id, data) {
    return this.request(`/incidents/${id}`, { method: 'PUT', body: JSON.stringify(data) });
  }
  deleteIncident(id) {
    return this.request(`/incidents/${id}`, { method: 'DELETE' });
  }
  startInvestigation(incidentId) {
    return this.request(`/incidents/${incidentId}/investigate`, { method: 'POST' });
  }

  // Investigations
  getInvestigations(params = {}) {
    const q = new URLSearchParams(params).toString();
    return this.request(`/investigations?${q}`);
  }
  getInvestigation(id) {
    return this.request(`/investigations/${id}`);
  }
  stopInvestigation(id) {
    return this.request(`/investigations/${id}/stop`, { method: 'POST' });
  }
  rerunInvestigation(id) {
    return this.request(`/investigations/${id}/rerun`, { method: 'POST' });
  }
  getTimeline(id) {
    return this.request(`/investigations/${id}/timeline`);
  }
  getCorrelations(id) {
    return this.request(`/investigations/${id}/correlations`);
  }
  getFindings(id) {
    return this.request(`/investigations/${id}/findings`);
  }
  getReport(id) {
    return this.request(`/investigations/${id}/report`);
  }
  approveInvestigation(id, data = {}) {
    return this.request(`/investigations/${id}/approve`, { method: 'POST', body: JSON.stringify(data) });
  }
  rejectInvestigation(id, data = {}) {
    return this.request(`/investigations/${id}/reject`, { method: 'POST', body: JSON.stringify(data) });
  }
  approveFinding(invId, findingId, data) {
    return this.request(`/investigations/${invId}/findings/${findingId}/approve`, { method: 'POST', body: JSON.stringify(data) });
  }

  // Evidence
  getEvidence(params = {}) {
    const q = new URLSearchParams(params).toString();
    return this.request(`/evidence?${q}`);
  }
  getEvidenceItem(id) {
    return this.request(`/evidence/${id}`);
  }
  uploadEvidence(formData) {
    const headers = {};
    if (this.token) headers['Authorization'] = `Bearer ${this.token}`;
    return fetch(`${API_BASE}/evidence/upload`, { method: 'POST', headers, body: formData }).then(r => r.json());
  }

  // Dashboard
  getDashboardStats() {
    return this.request('/dashboard/stats');
  }

  // Audit logs
  getAuditLogs(params = {}) {
    const q = new URLSearchParams(params).toString();
    return this.request(`/audit-logs?${q}`);
  }

  // Users
  getUsers() {
    return this.request('/users');
  }
  getRoles() {
    return this.request('/users/roles');
  }

  // Notifications
  getNotifications(params = {}) {
    const q = new URLSearchParams(params).toString();
    return this.request(`/notifications?${q}`);
  }
  markNotificationsRead() {
    return this.request('/notifications/read', { method: 'POST' });
  }

  // Documents
  getDocuments() {
    return this.request('/documents');
  }
  createDocument(data) {
    return this.request('/documents', { method: 'POST', body: JSON.stringify(data) });
  }
}

export const api = new ApiService();
export default api;

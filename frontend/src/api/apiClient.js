import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001';
const PORTFOLIO_API_URL = import.meta.env.VITE_PORTFOLIO_API_URL || 'http://localhost:8002';
const BOOKING_API_URL = import.meta.env.VITE_BOOKING_API_URL || 'http://localhost:8003';

// Создание экземпляров axios для каждого сервиса
const apiClients = {
  auth: axios.create({
    baseURL: API_BASE_URL,
    headers: {
      'Content-Type': 'application/json',
    },
  }),
  portfolio: axios.create({
    baseURL: PORTFOLIO_API_URL,
    headers: {
      'Content-Type': 'application/json',
    },
  }),
  booking: axios.create({
    baseURL: BOOKING_API_URL,
    headers: {
      'Content-Type': 'application/json',
    },
  }),
};

// Добавление токена авторизации к запросам
const setupAuthInterceptor = (client) => {
  client.interceptors.request.use(
    (config) => {
      const token = localStorage.getItem('accessToken');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    },
    (error) => Promise.reject(error)
  );

  client.interceptors.response.use(
    (response) => response,
    async (error) => {
      const originalRequest = error.config;

      // Если ошибка 401 и это не повторный запрос
      if (error.response?.status === 401 && !originalRequest._retry) {
        originalRequest._retry = true;

        // Пробуем обновить токен
        const refreshToken = localStorage.getItem('refreshToken');
        if (refreshToken) {
          try {
            const response = await axios.post(`${API_BASE_URL}/api/v1/auth/refresh`, {
              refresh_token: refreshToken,
            });

            const { access_token, refresh_token } = response.data;
            localStorage.setItem('accessToken', access_token);
            localStorage.setItem('refreshToken', refresh_token);

            originalRequest.headers.Authorization = `Bearer ${access_token}`;
            return apiClients.auth(originalRequest);
          } catch (refreshError) {
            // Если не удалось обновить токен - выходим
            localStorage.removeItem('accessToken');
            localStorage.removeItem('refreshToken');
            window.location.href = '/login';
          }
        } else {
          window.location.href = '/login';
        }
      }

      return Promise.reject(error);
    }
  );
};

// Настройка интерцепторов для всех клиентов
Object.values(apiClients).forEach(setupAuthInterceptor);

// Auth API
export const authAPI = {
  register: (data) => apiClients.auth.post('/api/v1/auth/register', data),
  login: (data) => apiClients.auth.post('/api/v1/auth/login', data),
  logout: (refreshToken) => apiClients.auth.post('/api/v1/auth/logout', { refresh_token: refreshToken }),
  getMe: () => apiClients.auth.get('/api/v1/auth/me'),
  updateProfile: (data) => apiClients.auth.put('/api/v1/auth/me', data),
};

// Portfolio API
export const portfolioAPI = {
  // Photos
  uploadPhoto: (formData) =>
    apiClients.portfolio.post('/api/v1/portfolio/photos/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),
  getPhotos: (params) => apiClients.portfolio.get('/api/v1/portfolio/photos', { params }),
  getPhoto: (id) => apiClients.portfolio.get(`/api/v1/portfolio/photos/${id}`),
  updatePhoto: (id, data) => apiClients.portfolio.put(`/api/v1/portfolio/photos/${id}`, data),
  deletePhoto: (id) => apiClients.portfolio.delete(`/api/v1/portfolio/photos/${id}`),

  // Albums
  createAlbum: (data) => apiClients.portfolio.post('/api/v1/portfolio/albums', data),
  getAlbums: (params) => apiClients.portfolio.get('/api/v1/portfolio/albums', { params }),
  getAlbum: (id) => apiClients.portfolio.get(`/api/v1/portfolio/albums/${id}`),
  updateAlbum: (id, data) => apiClients.portfolio.put(`/api/v1/portfolio/albums/${id}`, data),
  deleteAlbum: (id) => apiClients.portfolio.delete(`/api/v1/portfolio/albums/${id}`),
  addPhotoToAlbum: (albumId, photoId) =>
    apiClients.portfolio.post(`/api/v1/portfolio/albums/${albumId}/photos`, { photo_id: photoId }),
  removePhotoFromAlbum: (albumId, photoId) =>
    apiClients.portfolio.delete(`/api/v1/portfolio/albums/${albumId}/photos/${photoId}`),

  // Access
  grantAlbumAccess: (albumId, data) =>
    apiClients.portfolio.post(`/api/v1/portfolio/albums/${albumId}/access`, data),
  getAlbumByAccessToken: (token) =>
    apiClients.portfolio.get(`/api/v1/portfolio/albums/access/${token}`),
};

// Booking API
export const bookingAPI = {
  // Bookings
  createBooking: (data) => apiClients.booking.post('/api/v1/bookings', data),
  getBookings: (params) => apiClients.booking.get('/api/v1/bookings', { params }),
  getBooking: (id) => apiClients.booking.get(`/api/v1/bookings/${id}`),
  updateBooking: (id, data) => apiClients.booking.put(`/api/v1/bookings/${id}`, data),
  updateBookingStatus: (id, data) =>
    apiClients.booking.patch(`/api/v1/bookings/${id}/status`, data),
  cancelBooking: (id, reason) =>
    apiClients.booking.post(`/api/v1/bookings/${id}/cancel`, null, { params: { reason } }),
  setBookingAlbum: (id, albumId) =>
    apiClients.booking.post(`/api/v1/bookings/${id}/album`, null, { params: { album_id: albumId } }),

  // Availability
  createAvailabilitySlot: (data) => apiClients.booking.post('/api/v1/bookings/availability', data),
  getAvailabilitySlots: (params) =>
    apiClients.booking.get('/api/v1/bookings/availability', { params }),
  deleteAvailabilitySlot: (id) => apiClients.booking.delete(`/api/v1/bookings/availability/${id}`),

  // Reviews
  createReview: (bookingId, data) =>
    apiClients.booking.post(`/api/v1/bookings/${bookingId}/review`, data),
  getReviews: (params) => apiClients.booking.get('/api/v1/bookings/reviews', { params }),
  getPhotographerStats: (photographerId) =>
    apiClients.booking.get(`/api/v1/bookings/photographers/${photographerId}/stats`),
};

export default apiClients;

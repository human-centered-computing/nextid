package com.muratdelen.nextid.preferences;

import jakarta.ws.rs.Consumes;
import jakarta.ws.rs.OPTIONS;
import jakarta.ws.rs.PUT;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.core.MediaType;
import jakarta.ws.rs.core.Response;
import org.keycloak.Config;
import org.keycloak.models.ClientModel;
import org.keycloak.models.KeycloakSession;
import org.keycloak.models.KeycloakSessionFactory;
import org.keycloak.models.RealmModel;
import org.keycloak.models.UserModel;
import org.keycloak.services.managers.AppAuthManager;
import org.keycloak.services.resource.RealmResourceProvider;
import org.keycloak.services.resource.RealmResourceProviderFactory;

import java.util.Map;
import java.util.Set;

/** Only the current NextLife user's own language preference is writable. */
@jakarta.ws.rs.ext.Provider
public final class PreferencesResourceFactory implements RealmResourceProviderFactory {
    private static final String CLIENT = "nextlife-web";
    private static final String AUDIENCE = "nextid-self-preferences";
    private static final Set<String> LOCALES = Set.of("en", "tr", "de", "ar", "ku", "es", "ja", "zh-CN", "fr", "ru");

    @Override
    public RealmResourceProvider create(KeycloakSession session) {
        return new RealmResourceProvider() {
            @Override public Object getResource() { return new LocaleResource(session); }
            @Override public void close() {}
        };
    }

    @Override public String getId() { return "nextid-language"; }
    @Override public void init(Config.Scope config) {}
    @Override public void postInit(KeycloakSessionFactory factory) {}
    @Override public void close() {}

    @jakarta.ws.rs.ext.Provider
    public static final class LocaleResource {
        private final KeycloakSession session;
        LocaleResource(KeycloakSession session) { this.session = session; }

        @OPTIONS
        public Response options() {
            String origin = allowedOrigin();
            if (origin == null) return Response.status(403).build();
            return response(204, origin)
                .header("Access-Control-Allow-Methods", "PUT")
                .header("Access-Control-Allow-Headers", "Authorization, Content-Type")
                .build();
        }

        @PUT
        @Consumes(MediaType.APPLICATION_JSON)
        @Produces(MediaType.APPLICATION_JSON)
        public Response setLocale(Map<String, Object> body) {
            String origin = allowedOrigin();
            if (origin == null) return Response.status(403).build();
            var auth = new AppAuthManager.BearerTokenAuthenticator(session).setAudience(AUDIENCE).authenticate();
            if (auth == null || auth.session() == null || auth.user() == null || !auth.user().isEnabled() ||
                auth.user().isServiceAccount() || auth.client() == null || !CLIENT.equals(auth.client().getClientId())) {
                return response(401, origin).build();
            }
            RealmModel realm = session.getContext().getRealm();
            if (body == null || body.size() != 1 || !(body.get("locale") instanceof String locale) ||
                !LOCALES.contains(locale) || realm.getSupportedLocalesStream().noneMatch(locale::equals)) {
                return response(400, origin).build();
            }
            auth.user().setSingleAttribute(UserModel.LOCALE, locale);
            return response(200, origin).entity(Map.of("locale", locale)).build();
        }

        private String allowedOrigin() {
            var context = session.getContext();
            RealmModel realm = context.getRealm();
            if (realm == null || "master".equals(realm.getName())) return null;
            String origin = context.getRequestHeaders().getHeaderString("Origin");
            ClientModel client = realm.getClientByClientId(CLIENT);
            return origin != null && client != null && client.isEnabled() &&
                client.getWebOrigins().contains(origin) ? origin : null;
        }

        private Response.ResponseBuilder response(int status, String origin) {
            return Response.status(status).header("Access-Control-Allow-Origin", origin)
                .header("Vary", "Origin").header("Cache-Control", "no-store");
        }
    }
}

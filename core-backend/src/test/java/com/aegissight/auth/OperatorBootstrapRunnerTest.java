package com.aegissight.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.aegissight.auth.domain.entity.User;
import com.aegissight.auth.domain.repository.UserRepository;
import com.aegissight.auth.infrastructure.bootstrap.OperatorBootstrapRunner;
import java.time.Instant;
import java.util.Optional;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.boot.DefaultApplicationArguments;
import org.springframework.security.crypto.password.PasswordEncoder;

class OperatorBootstrapRunnerTest {

    private final UserRepository userRepository = org.mockito.Mockito.mock(UserRepository.class);
    private final PasswordEncoder passwordEncoder = org.mockito.Mockito.mock(PasswordEncoder.class);
    private final DefaultApplicationArguments arguments = new DefaultApplicationArguments(new String[0]);

    @Test
    void doesNothingWhenBootstrapCredentialsAreNotConfigured() {
        runner("", "", "Operator").run(arguments);

        verify(userRepository, never()).save(any(User.class));
    }

    @Test
    void createsOperatorWithEncodedPasswordWhenConfigured() {
        when(userRepository.findByUsername("first.operator@example.test")).thenReturn(Optional.empty());
        when(passwordEncoder.encode("a-long-bootstrap-password")).thenReturn("encoded-password");

        runner("first.operator@example.test", "a-long-bootstrap-password", "First Operator").run(arguments);

        ArgumentCaptor<User> saved = ArgumentCaptor.forClass(User.class);
        verify(userRepository).save(saved.capture());
        assertEquals("first.operator@example.test", saved.getValue().getUsername());
        assertEquals("encoded-password", saved.getValue().getPasswordHash());
        assertEquals("First Operator", saved.getValue().getDisplayName());
        assertEquals("OPERATOR", saved.getValue().getRole());
    }

    @Test
    void leavesExistingAccountAlone() {
        when(userRepository.findByUsername("first.operator@example.test"))
                .thenReturn(Optional.of(new User(
                        UUID.randomUUID(),
                        "first.operator@example.test",
                        "existing-hash",
                        "Existing Operator",
                        "OPERATOR",
                        Instant.now()
                )));

        runner("first.operator@example.test", "a-long-bootstrap-password", "First Operator").run(arguments);

        verify(userRepository, never()).save(any(User.class));
        verify(passwordEncoder, never()).encode(any());
    }

    @Test
    void replacesOnlyTheKnownLockedSeedPassword() {
        User lockedSeed = new User(
                UUID.randomUUID(),
                "operator@aegissight.local",
                "!!LOCKED_ACCOUNT_ROTATE_BEFORE_DEPLOY!!",
                "Control Room Operator",
                "OPERATOR",
                Instant.now()
        );
        when(userRepository.findByUsername(lockedSeed.getUsername())).thenReturn(Optional.of(lockedSeed));
        when(passwordEncoder.encode("a-long-bootstrap-password")).thenReturn("encoded-password");

        runner(lockedSeed.getUsername(), "a-long-bootstrap-password", "First Operator").run(arguments);

        ArgumentCaptor<User> saved = ArgumentCaptor.forClass(User.class);
        verify(userRepository).save(saved.capture());
        assertEquals(lockedSeed.getId(), saved.getValue().getId());
        assertEquals("encoded-password", saved.getValue().getPasswordHash());
        assertEquals(lockedSeed.getDisplayName(), saved.getValue().getDisplayName());
    }

    @Test
    void rejectsPartialCredentials() {
        assertThrows(IllegalStateException.class,
                () -> runner("first.operator@example.test", "", "Operator").run(arguments));
    }

    @Test
    void rejectsShortPassword() {
        assertThrows(IllegalStateException.class,
                () -> runner("first.operator@example.test", "too-short", "Operator").run(arguments));
    }

    private OperatorBootstrapRunner runner(String username, String password, String displayName) {
        return new OperatorBootstrapRunner(userRepository, passwordEncoder, username, password, displayName);
    }
}

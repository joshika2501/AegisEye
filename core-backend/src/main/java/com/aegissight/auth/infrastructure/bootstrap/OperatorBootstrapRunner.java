package com.aegissight.auth.infrastructure.bootstrap;

import com.aegissight.auth.domain.entity.User;
import com.aegissight.auth.domain.repository.UserRepository;
import java.time.Instant;
import java.util.Optional;
import java.util.UUID;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;

/** Creates the first operator only when explicitly configured at startup. */
@Component
public class OperatorBootstrapRunner implements ApplicationRunner {

    private static final int MIN_PASSWORD_LENGTH = 16;
    private static final String LOCKED_PASSWORD_MARKER = "!!LOCKED_ACCOUNT_ROTATE_BEFORE_DEPLOY!!";

    private final UserRepository userRepository;
    private final PasswordEncoder passwordEncoder;
    private final String username;
    private final String password;
    private final String displayName;

    public OperatorBootstrapRunner(
            UserRepository userRepository,
            PasswordEncoder passwordEncoder,
            @Value("${aegissight.bootstrap.operator.username:}") String username,
            @Value("${aegissight.bootstrap.operator.password:}") String password,
            @Value("${aegissight.bootstrap.operator.display-name:Operator}") String displayName
    ) {
        this.userRepository = userRepository;
        this.passwordEncoder = passwordEncoder;
        this.username = username;
        this.password = password;
        this.displayName = displayName;
    }

    @Override
    public void run(ApplicationArguments args) {
        boolean hasUsername = StringUtils.hasText(username);
        boolean hasPassword = StringUtils.hasText(password);

        if (!hasUsername && !hasPassword) {
            return;
        }
        if (!hasUsername || !hasPassword) {
            throw new IllegalStateException(
                    "Set both BOOTSTRAP_OPERATOR_USERNAME and BOOTSTRAP_OPERATOR_PASSWORD, or neither"
            );
        }
        if (password.length() < MIN_PASSWORD_LENGTH) {
            throw new IllegalStateException("BOOTSTRAP_OPERATOR_PASSWORD must be at least 16 characters");
        }

        Optional<User> existingUser = userRepository.findByUsername(username);
        if (existingUser.isPresent()) {
            User user = existingUser.get();
            if (LOCKED_PASSWORD_MARKER.equals(user.getPasswordHash())) {
                userRepository.save(new User(
                        user.getId(),
                        user.getUsername(),
                        passwordEncoder.encode(password),
                        user.getDisplayName(),
                        user.getRole(),
                        user.getCreatedAt()
                ));
            }
            return;
        }

        userRepository.save(new User(
                UUID.randomUUID(),
                username,
                passwordEncoder.encode(password),
                displayName,
                "OPERATOR",
                Instant.now()
        ));
    }
}

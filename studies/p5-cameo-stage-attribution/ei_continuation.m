function output = ei_continuation(xy,measure,start,budget,mode,initial_count)
assert(strcmp(mode,'ei'), 'E218:Acquisition','Only composition EI is eligible.');
scores = NaN(1,budget-initial_count);
paid = start;
value = measure(paid);
count = size(xy,1);
failure = [];
for t = 1:(budget-numel(start))
    candidates = setdiff(1:count,paid);
    [ordered,order] = sort(paid);
    try
        mdl = fitrgp(xy(ordered,:),value(order));
        [mu,sd] = predict(mdl,xy(candidates,:));
        assert(all(isfinite(mu)) && all(isfinite(sd)) && all(sd>=0), ...
            'E215:NonfinitePrediction','The GP returned an invalid prediction.');
        if strcmp(mode,'ucb')
            multiplier = sqrt(2*log(count*(t^2)*(pi^2)/(6*.1)));
            score = mu+multiplier*sd;
        else
            improvement = mu-max(value);
            score = max(improvement,0);
            positive = sd>0;
            z = improvement(positive)./sd(positive);
            score(positive) = improvement(positive).*normcdf(z)+sd(positive).*normpdf(z);
        end
        [~,at] = max(score);
        chosen = candidates(at);
        scores(numel(paid)+1-initial_count) = score(at);
        next = measure(chosen);
        paid(end+1) = chosen;
        value(end+1,1) = next;
    catch failure
        break
    end
end
if ~isempty(failure)
    rethrow(failure)
end
output = describe(paid,value,failure);
output.selected_score = scores;
end


function output = describe(paid,observed,failure)
output = struct('paid',paid,'observed',observed(:)','status','complete','failure_id','','failure_message','','failure_stack',[]);
if ~isempty(failure)
    output.status = 'native_stop';
    output.failure_id = failure.identifier;
    output.failure_message = failure.message;
    output.failure_stack = failure.stack;
end
end
